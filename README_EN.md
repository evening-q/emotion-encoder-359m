# 中文情绪编码器 / Chinese Emotion Encoder — Probe v0.1 (Research Preview)


> 2026-12-18 起中文显示名统一为 **中文情绪编码器**；曾用名「359M 情绪编码器 / 359M Emotion Encoder」，仅指同一个 v0.1。
> 它不是对话模型；本项目的短对话模型另见 **情 · 359M 短对话模型 v0.1**（qing-359m-short-chat）。

> **Status: publicly released · non-commercial research preview (2026-12-17).**
> A lightly specialized text **emotion encoder / classifier** built on our from-scratch 359M Chinese language model `E3_350m_3b`. It is **not** a chat model, **not** a validated "emotion organ", and does **not** show that emotion states drive a host LLM.

Former draft name: "359M Emotion Organ / Emotion Organ v0.1" — internal alias only. Use **Emotion Encoder / Probe** in every capability claim.

**Where to find it**:

- Hugging Face: <https://huggingface.co/evening-q/emotion-encoder-359m>
- ModelScope: <https://modelscope.cn/models/eveningQ/emotion-encoder-359m>
- GitHub (code and docs): <https://github.com/evening-q/emotion-encoder-359m>

## What it does

- Input: one short Chinese text (script truncates to 256 tokens).
- Default output: `emotion_5` probabilities (`angry`, `fear`, `joy`, `neutral`, `sad`), a `valence` / `arousal` pair obtained by multiplying those probabilities with the `va_map.json` class prototypes, `confidence` (maximum class probability, **not calibrated**), and `top_emotion`.
- Optional `--experimental-six`: a 6-class + intensity head on `qwen1800_v3` weak labels. **Intensity does not beat the fair expectation baseline**; experimental only.
- The `step()` helper is an arithmetic demo (`s_t = λ·s_{t-1} + (1−λ)·e_t`); it is not evidence of a working state layer or host control.

## Honest results

| Item | Result |
|---|---:|
| **Main model `organ_v1`, SMP2020 5-class clean test (n=2,866)** | **acc 0.7477 / macro-F1 0.7246** |
| Same model, full test (n=2,976; footnote only) | acc 0.7530 / macro-F1 0.7289 |
| Bag-of-characters baseline | ≈0.642 / ≈0.600 |
| S1 frozen last+mean probe (5 seeds) | 0.7191 ± .0068 / 0.6855 ± .0060 |
| Cross-domain weibo4 3-class (3,000, balanced) | acc 0.4833 / macro-F1 0.4733 (not usable cross-domain) |
| qwen1800_v3 6-class (weak labels, test 271) | acc 0.765 / macro-F1 0.763 (auxiliary only) |
| intensity head (test 271) | MAE 0.1111 vs fair expected baseline 0.1092 — does not win |

- **Clean test removes 110 / 2,976 near-duplicate items (Jaccard ≥ 0.5 with train). Use 0.7477 / 0.7246 as the headline.**
- Versus bag-of-characters: `organ_v1` clean is about **+10.6pp acc / +12.5pp macro-F1** (bag numbers are rounded to 3 decimals, so these are approximate). **+7.7pp acc / +8.6pp macro-F1 belongs to the S1 frozen probe, not to organ_v1.**
- The old "intensity oracle 0.1027" used true labels and has been withdrawn as a baseline.
- V/A is a discrete class-prototype mapping, **not human continuous ratings**.
- The 6-class head's confidence is overconfident (ECE ≈ .133), and only a small-sample temperature fit (n=271) reduced it to ≈ .0646; the default script does not calibrate and the 5-class main model is not calibrated.
- The 2026-12-17 state-reflection test found no reliable numeric V/A state tracking (C2 b≈0); numeric injection was negative/unstable while explicit natural-language instructions (C4) did move outputs. Do not claim "emotion state drives generation". The S4 24/24 saturation and n=1 demo are not evidence.
- A 60-character kitten narrative was classified as neutral .996 by the earlier 6-class head; the 5-class main model has not been systematically evaluated on long narratives.
- Not for diagnosis, personal emotion inference, emotional companionship, or high-stakes decisions.

## Quick start

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python organ_infer.py --text "我太开心了！今天拿到录取通知书了！"
python organ_infer.py --file examples_input.txt
```

Expected default output is saved in `examples_outputs.json`. Tested on Windows 11 / Python 3.12.14 / torch 2.11.0+cu128 / tokenizers 0.23.3 / numpy 2.5.5; CPU was also verified. Experimental 6-class mode: add `--experimental-six`.

## Files

- `organ_infer.py` (historical filename) — self-contained inference entry point; default 5-class; resources resolved relative to the package.
- `emo160/{__init__,config,model}.py`, `configs/model_config.json`, `tokenizer/bpe32k.json`, `emo_organ/` — minimal model code, config, tokenizer, `organ_v1.pt`, `va_map.json`, optional `s3_intensity_head.pt` + `s3_norm.npz`.
- `TECHNICAL_REPORT.md`, `MODEL_CARD.md`, `RELEASE_CHECKLIST.md`, `examples_*`, `SHA256SUMS.txt`.
- `LICENSE` (our own code, Apache-2.0), `NOTICE`, `LICENSE-WEIGHTS.md` (weights: non-commercial research licence only), `THIRD_PARTY_DATA_NOTICE.md` (dataset provenance and licence evidence).

## Licensing

Our own code is Apache-2.0. **Weight files are publicly available for non-commercial research, study and evaluation only, under `LICENSE-WEIGHTS.md`; commercial use is not permitted.** Redistribution must include that licence and the notices. For a commercial licence, data-rights clarification, or takedown/correction requests, contact **3176721439@qq.com** (subject: "359M Emotion Encoder 权重许可").

Licence status of the training data is **not cleared**: SMP2020-EWECT, qwen1800_v3 (LCCC-derived weak labels) and weibo4 each have missing or conflicting licence evidence, see `THIRD_PARTY_DATA_NOTICE.md`. We obtained no explicit written permission to redistribute fine-tuned derivative weights; this release is therefore a non-commercial research preview with a takedown/revision path, and we do not claim the rights are cleared. The package does not contain raw dataset texts. Nothing here is legal advice.
