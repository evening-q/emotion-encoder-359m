---
license: other
license_name: emotion-encoder-weights-license-v0.1
license_link: https://huggingface.co/evening-q/emotion-encoder-359m/blob/main/LICENSE-WEIGHTS.md
language:
  - zh
tags:
  - emotion
  - text-classification
  - chinese
  - encoder
  - non-commercial
library_name: pytorch
pipeline_tag: text-classification
---

# 中文情绪编码器 / Probe v0.1（研究预览）


> 2026-12-18 起中文显示名统一为 **中文情绪编码器**；曾用名「359M 情绪编码器 / 359M Emotion Encoder」，仅指同一个 v0.1。
> 它不是对话模型；本项目的短对话模型另见 **情 · 359M 短对话模型 v0.1**（qing-359m-short-chat）。

> 状态：**已公开发布 · 非商用研究预览**（2026-12-17）。
> 一句话：在从零自训的 359M 中文语言模型 `E3_350m_3b` 上做轻量特化得到的**文本情绪分类器 / 编码器**。默认输出 SMP2020 的 5 类情绪概率，以及由类别原型映射出的 V/A；不是对话模型，不是 1B，也不是已经验证的“情感器官”。

**曾用名**：359M 情感器官 / Emotion Organ（仅作项目内部代号；能力描述一律用 Emotion Encoder / Probe）。

**发布地址**：

- Hugging Face：<https://huggingface.co/evening-q/emotion-encoder-359m>
- ModelScope：<https://modelscope.cn/models/eveningQ/emotion-encoder-359m>
- GitHub（代码与文档，不含 1.6GB 主权重）：<https://github.com/evening-q/emotion-encoder-359m>

## 它能做什么

- 输入一条中文短文本（脚本按 256 token 截断），输出：
  - `emotion_5`：`angry / fear / joy / neutral / sad` 五类概率；
  - `valence` / `arousal`：由 5 类概率 × `va_map.json` 原型映射得到（不是人类连续情绪评分）；
  - `confidence`：最大类概率（**未校准**）；`top_emotion`。
- 可选 `--experimental-six`：`qwen1800_v3` 的 6 类 + intensity 实验头；弱标签，intensity **未过公平基线**，只作实验项。
- 代码里保留 `step()` 公式演示：`s_t = λ·s_{t-1} + (1−λ)·e_t`。这只是算术后处理，**没有证据表明它能让宿主跟随或驱动生成**。

## 它不能做什么 / 已知硬伤

- 不具跨域可用性：SMP2020 主模型在 weibo4 3 类上 acc 0.4833（随机 .333）。
- 长叙事/书面语脆弱：早期 6 类头把 60 字“救助小奶猫”叙事判成 neutral 0.996；5 类主模型未做长叙事系统评测。
- intensity 不推荐作为正式输出：head MAE 0.1111，公平基线 0.1092（没赢）；旧的 oracle 0.1027 已撤回。
- V/A 只是离散类别的原型映射，不是人类连续标注。
- 6 类头上的 confidence ECE 约 .133（过自信）；小样本温度校准后约 .0646，但默认脚本不做校准，主模型未系统校准。
- 状态反射实验**不支持**“数值 V/A 被宿主消费 / 情绪驱动生成”；S4 的 24/24 全对是提示线索/任务饱和的结果，不作证据（初版 n=1 仅作演示）。
- 不是心理诊断、不是情绪识别产品、不做情感陪伴，也不应用于推断真实个人。

## 主结果（数字必须带口径）

| 项目 | 结果 |
|---|---:|
| **主模型 `organ_v1` · SMP2020 5 类 clean test（n=2,866）** | **acc 0.7477 / macro-F1 0.7246** |
| 同一模型全 test（n=2,976；附注） | acc 0.7530 / macro-F1 0.7289 |
| 字袋线性基线 | ≈0.642 / ≈0.600 |
| S1 冻结探针 last+mean（5 seed） | 0.7191 ± .0068 / 0.6855 ± .0060 |
| 跨域 weibo4 3 类（3,000，均衡） | acc 0.4833 / macro-F1 0.4733 |
| qwen1800_v3 6 类（弱标签，test 271） | acc 0.765 / macro-F1 0.763（辅助结果） |
| intensity 头（test 271） | MAE 0.1111 vs 公平期望基线 0.1092（未赢） |

- **clean test 去掉了 110 / 2,976 条与训练集近重复（Jaccard≥0.5）的样本**；对外主数字只用 clean 的 0.7477 / 0.7246。
- **对字袋**：`organ_v1` clean 约 **+10.6pp acc / +12.5pp macro-F1**（字袋只保留 3 位小数，属近似）。**+7.7pp acc / +8.6pp macro-F1 是 S1 冻结探针相对字袋的差，不是主模型行的差。**
- 完整实验、负面结果与泄漏复核见 `TECHNICAL_REPORT.md`；能力/局限见 `MODEL_CARD.md`。

## 快速开始（发布包自包含）

要求 Python ≥3.10；依赖见 `requirements.txt`。在发布包根目录执行：

```powershell
# Windows PowerShell（Linux/macOS 用对应 venv 激活命令）
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python organ_infer.py --text "我太开心了！今天拿到录取通知书了！"
python organ_infer.py --file examples_input.txt
```

预期单条输出（默认 5 类）：

```json
{
  "emotion_5": {"angry": 0.0, "fear": 0.0, "joy": 1.0, "neutral": 0.0, "sad": 0.0},
  "valence": 0.8,
  "arousal": 0.65,
  "confidence": 1.0,
  "top_emotion": "joy"
}
```

`examples_input.txt` 的 5 条输出已保存到 `examples_outputs.json`；默认应在 CPU / CUDA 上得到同样结果（浮点可能最后一位略差）。
测试环境：Windows 11 / Python 3.12.14 / tokenizers 0.23.3 / numpy 2.5.5。已验证 CUDA（torch 2.11.0+cu128）与全新 venv CPU（torch 2.11.0+cpu）；把发布包单独复制到干净目录后，用全新 CPU venv 跑 `--file examples_input.txt`，5 条默认输出与 `examples_outputs.json` 完全一致，且 `--experimental-six` 也已通过。全程只用包内资源。

实验头（**不要**当默认能力宣传）：

```powershell
python organ_infer.py --text "我害怕明天的结果。" --experimental-six
```

它会输出 `emotion_6`（anxious / anticipation / calm / compassion / joy / neutral）和 `intensity`。

## 发布包里有什么

```
emo_organ_release/
├─ organ_infer.py                    # 自包含推理入口（默认 5 类）
├─ requirements.txt
├─ emo160/__init__.py, config.py, model.py   # 最小模型定义依赖
├─ configs/model_config.json        # 仅模型结构；无开发机路径
├─ tokenizer/bpe32k.json            # BPE32k 词表
├─ emo_organ/
│  ├─ organ_v1.pt                   # 359M 主模型（含完整 base.* 权重 + 5 类头）
│  ├─ va_map.json                   # 原型映射表
│  ├─ s3_intensity_head.pt          # 可选 6 类+intensity 实验头
│  └─ s3_norm.npz                   # 实验头标准化统计
├─ examples_input.txt, examples_outputs.json
├─ README.md, README_EN.md, MODEL_CARD.md, TECHNICAL_REPORT.md
├─ LICENSE                          # 自有代码：Apache-2.0
├─ NOTICE
├─ LICENSE-WEIGHTS.md               # 权重许可：仅限非商业研究使用
├─ THIRD_PARTY_DATA_NOTICE.md       # 数据来源、许可证据与未核实项
├─ RELEASE_CHECKLIST.md, SHA256SUMS.txt
```

`organ_v1.pt` 已含完整 `base.*` 权重，推理不需要另外的预训练 checkpoint；脚本只从包内相对位置找资源，不依赖开发机的项目根目录。GitHub 仓库本身不含 1.6GB 主权重（`SHA256SUMS.txt` 中仍保留其校验值）；从 GitHub 克隆后如需运行默认 5 类推理，请先从 Hugging Face 或 ModelScope 下载完整发布包（并把 `emo_organ/organ_v1.pt` 放到 `emo_organ/`）。

## 许可与数据

- **本项目自有代码**（含 `organ_infer.py`、`emo160/model.py`、`emo160/config.py`、文档）按 **Apache-2.0** 提供，见 `LICENSE` 与 `NOTICE`。
- **权重文件**（`organ_v1.pt`、`s3_intensity_head.pt`、`s3_norm.npz`、`va_map.json`）按 **《359M Emotion Encoder / Probe v0.1 权重许可（非商业研究许可）》** 公开提供，仅限非商业研究、学习与评测；**不得商用**。再分发须附带该许可与声明。见 `LICENSE-WEIGHTS.md`。
- **商用许可、数据权利澄清、下架/纠错**：联系 **3176721439@qq.com**（QQ 邮箱），邮件主题请注明“359M Emotion Encoder 权重许可”。
- 三份数据（SMP2020-EWECT、LCCC 经 qwen1800_v3、weibo4）的来源与许可核实情况见 `THIRD_PARTY_DATA_NOTICE.md`：**许可未核实**。项目方未取得关于衍生权重再分发的明确书面授权，因此本次发布按“非商用研究预览 + 保留撤回”方式提供，**不宣称已清权**。旧稿“SMP2020 原许可写明仅研究用途”的说法没有找到官方原文依据，已撤回。
- 本说明不是法律意见；发布范围与决定记录见 `RELEASE_CHECKLIST.md`。

## 引用 / 致谢

- 底座、词表与代码：情 · emo160 项目。
- 数据：SMP2020-EWECT；LCCC（经 qwen1800_v3 弱标注）；simplifyweibo_4_moods（weibo4，仅跨域测试）。
- 理论：阿诺兴、维果茨基、鲁利亚、洛莫夫等只是启发，不是实验证据。
