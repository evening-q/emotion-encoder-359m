# -*- coding: utf-8 -*-
"""359M 情绪编码器 / Probe v0.1 · 自包含推理脚本（research preview）。

默认输出：SMP2020 5 类概率（angry / fear / joy / neutral / sad），以及由
`va_map.json` 的离散类原型映射出的 V/A 和最大类概率 confidence。

`--experimental-six` 才加载 qwen1800_v3 的 6 类 + intensity 头；它的标签是
Qwen 弱标注，intensity 没有赢过按类别均值的期望基线，只作为实验项保留。

用法（在发布包根目录）：
  python organ_infer.py --text "我太开心了！"
  python organ_infer.py --file examples_input.txt
  python organ_infer.py --text "..." --experimental-six

注意：`organ_infer.py` 是历史文件名；这里输出的只是文本情绪分类/原型映射，
不是“已经验证能驱动作答主模型”的器官，也不是心理诊断工具。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Iterable

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from tokenizers import Tokenizer

from emo160.config import ModelConfig
from emo160.model import EmoGPT

CL6 = ["anxious", "anticipation", "calm", "compassion", "joy", "neutral"]
CL5 = ["angry", "fear", "joy", "neutral", "sad"]
EMO_DIR = HERE / "emo_organ"
VA = json.loads((EMO_DIR / "va_map.json").read_text(encoding="utf-8"))
V6 = np.array([VA[c][0] for c in CL6], dtype=np.float32)
A6 = np.array([VA[c][1] for c in CL6], dtype=np.float32)
V5 = np.array([VA[c][0] for c in CL5], dtype=np.float32)
A5 = np.array([VA[c][1] for c in CL5], dtype=np.float32)


class Organ5(nn.Module):
    """organ_v1：359M 底座（后 4 层已特化）+ SMP2020 5 类头。

    organ_v1.pt 的 state 里是完整的 base.* 权重，因此不需要额外的预训练 ckpt。
    """

    def __init__(self, base: EmoGPT, hidden: int = 512):
        super().__init__()
        self.base = base
        self.head = nn.Sequential(
            nn.LayerNorm(2560), nn.Linear(2560, hidden), nn.GELU(),
            nn.Dropout(0.15), nn.Linear(hidden, 5),
        )

    def feats(self, idx: torch.Tensor) -> torch.Tensor:
        b = self.base
        x = b.embed(idx)
        cos = b.rope_cos.to(x.device, x.dtype)
        sin = b.rope_sin.to(x.device, x.dtype)
        for i, blk in enumerate(b.blocks):
            x = blk(x, cos, sin)
            if b.cond_inject is not None:
                x = b.cond_inject.inject_after(x, i + 1)
        return b.norm_f(x)

    def forward(self, idx: torch.Tensor, lens: torch.Tensor) -> torch.Tensor:
        h = self.feats(idx)
        B = idx.shape[0]
        last = h[torch.arange(B, device=h.device), lens - 1]
        mask = (torch.arange(idx.shape[1], device=h.device)[None, :] < lens[:, None])
        mean = (h * mask.float()[..., None]).sum(1) / lens[:, None]
        return self.head(torch.cat([last, mean], -1))


class Head6(nn.Module):
    """qwen1800_v3 的 6 类 + intensity 头（弱标签实验项）。"""

    def __init__(self, d: int = 2560, h: int = 512):
        super().__init__()
        self.cls = nn.Sequential(
            nn.LayerNorm(d), nn.Linear(d, h), nn.GELU(),
            nn.Dropout(0.15), nn.Linear(h, 6),
        )
        self.inten = nn.Sequential(
            nn.LayerNorm(d), nn.Linear(d, 256), nn.GELU(),
            nn.Dropout(0.15), nn.Linear(256, 1),
        )

    def forward(self, x: torch.Tensor):
        return self.cls(x), torch.sigmoid(self.inten(x).squeeze(-1))


class EmotionEncoder359M:
    """359M 情绪编码器。

    默认 `encode()` 走 5 类主结果。6 类/intensity 需要显式
    `load_experimental=True` 或调用 `encode_6class_experimental()`。
    """

    def __init__(self, device: str | None = None, *, load_experimental: bool = False):
        if device is None:
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dev = torch.device(device)
        self.tok = Tokenizer.from_file(str(HERE / "tokenizer" / "bpe32k.json"))

        cfg_dict = json.loads((HERE / "configs" / "model_config.json").read_text(encoding="utf-8"))
        cfg = ModelConfig(**cfg_dict)
        base = EmoGPT(cfg)
        self.model = Organ5(base).to(self.dev)

        payload = torch.load(EMO_DIR / "organ_v1.pt", map_location="cpu", weights_only=True)
        self.model.load_state_dict(payload["state"], strict=True)
        self.model.eval()
        for p in self.model.parameters():
            p.requires_grad = False

        _norm = np.load(EMO_DIR / "s3_norm.npz")
        self.mu = _norm["mu"].astype(np.float32)
        self.sd = _norm["sd"].astype(np.float32)
        self.head6: Head6 | None = None
        if load_experimental:
            self._load_experimental()

    def _load_experimental(self) -> None:
        if self.head6 is not None:
            return
        head = Head6().to(self.dev)
        payload = torch.load(EMO_DIR / "s3_intensity_head.pt", map_location="cpu", weights_only=True)
        head.load_state_dict(payload["state"], strict=True)
        head.eval()
        for p in head.parameters():
            p.requires_grad = False
        self.head6 = head

    @torch.no_grad()
    def _feats(self, texts: Iterable[str], bs: int = 64, maxlen: int = 256) -> np.ndarray:
        if isinstance(texts, str):
            texts = [texts]
        texts = list(texts)
        if not texts:
            return np.empty((0, 2560), dtype=np.float32)
        outs = []
        for st in range(0, len(texts), bs):
            chunk = texts[st:st + bs]
            seqs = [self.tok.encode(t).ids[:maxlen] for t in chunk]
            L = max(1, max(len(s) for s in seqs))
            x = torch.zeros((len(chunk), L), dtype=torch.long)
            lens = torch.zeros(len(chunk), dtype=torch.long)
            for i, s in enumerate(seqs):
                n = max(1, len(s))
                lens[i] = n
                if s:
                    x[i, :len(s)] = torch.tensor(s, dtype=torch.long)
            x = x.to(self.dev)
            if self.dev.type == "cuda":
                with torch.autocast(self.dev.type, dtype=torch.bfloat16):
                    h = self.model.feats(x)
            else:
                h = self.model.feats(x)
            B = len(chunk)
            last = h[torch.arange(B, device=h.device), lens.to(self.dev) - 1]
            mask = (torch.arange(L, device=h.device)[None, :] < lens.to(self.dev)[:, None])
            mean = (h * mask.float()[..., None]).sum(1) / lens.to(self.dev)[:, None]
            outs.append(torch.cat([last, mean], -1).float().cpu().numpy())
        return np.concatenate(outs)

    @torch.no_grad()
    def encode_5class(self, texts: Iterable[str] | str) -> list[dict]:
        """主结果：SMP2020 5 类概率 + 原型映射 V/A + confidence（未校准）。"""
        if isinstance(texts, str):
            texts = [texts]
        f = self._feats(texts)
        if len(f) == 0:
            return []
        # 5 类头吃的是原始 [last, mean] 特征，不做 s3_norm 标准化。
        lg = self.model.head(torch.from_numpy(f.astype(np.float32)).to(self.dev))
        P = F.softmax(lg.float(), -1).cpu().numpy()
        return [{
            "emotion_5": {k: round(float(v), 4) for k, v in zip(CL5, p)},
            "valence": round(float(p @ V5), 4),
            "arousal": round(float(p @ A5), 4),
            "confidence": round(float(p.max()), 4),
            "top_emotion": CL5[int(p.argmax())],
        } for p in P]

    @torch.no_grad()
    def encode_6class_experimental(self, texts: Iterable[str] | str) -> list[dict]:
        """实验项：qwen1800_v3 弱标签 6 类 + intensity（未过公平基线）。"""
        if isinstance(texts, str):
            texts = [texts]
        self._load_experimental()
        assert self.head6 is not None
        f = self._feats(texts)
        if len(f) == 0:
            return []
        fn = ((f - self.mu) / self.sd).astype(np.float32)
        lo, pint = self.head6(torch.from_numpy(fn).to(self.dev))
        P = F.softmax(lo.float(), -1).cpu().numpy()
        it = pint.cpu().numpy()
        return [{
            "emotion_6": {k: round(float(v), 4) for k, v in zip(CL6, p)},
            "valence": round(float(p @ V6), 4),
            "arousal": round(float(p @ A6), 4),
            "intensity": round(float(i), 4),
            "confidence": round(float(p.max()), 4),
            "top_emotion": CL6[int(p.argmax())],
        } for p, i in zip(P, it)]

    def encode(self, texts: Iterable[str] | str) -> list[dict]:
        """默认入口 = 5 类主结果；6 类请调用 encode_6class_experimental。"""
        return self.encode_5class(texts)

    def step(self, state, text: str, lam: float = 0.95):
        """可选后处理演示：s_t = λ·s_{t-1} + (1−λ)·[V,A]。

        这只是一个算术滤波（`state` 为上一轮 [V,A]），不是已验证的宿主驱动机制。
        """
        r = self.encode_5class([text])[0]
        e = np.array([r["valence"], r["arousal"]], dtype=np.float32)
        s = e if state is None else lam * np.asarray(state, dtype=np.float32) + (1 - lam) * e
        return s.astype(float).tolist()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="359M Emotion Encoder / Probe v0.1 (research preview)")
    ap.add_argument("--text", help="单条文本")
    ap.add_argument("--file", help="UTF-8 文本文件，一行一条")
    ap.add_argument("--experimental-six", action="store_true",
                    help="加载并输出 qwen1800_v3 6 类 + intensity 弱标签实验头")
    ap.add_argument("--device", choices=["cpu", "cuda", "auto"], default="auto")
    a = ap.parse_args(argv)

    if a.text is not None:
        texts = [a.text]
    elif a.file:
        with open(a.file, encoding="utf-8-sig") as fh:
            texts = [line.strip() for line in fh if line.strip()]
    else:
        texts = ["我太开心了！今天拿到录取通知书了！"]

    device = None if a.device == "auto" else a.device
    enc = EmotionEncoder359M(device=device, load_experimental=a.experimental_six)
    res = (enc.encode_6class_experimental(texts) if a.experimental_six
           else enc.encode_5class(texts))
    out = res if len(res) != 1 else res[0]
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
