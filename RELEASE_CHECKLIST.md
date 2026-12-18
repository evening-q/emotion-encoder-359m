# 359M 情绪编码器 / Probe v0.1 · 发布记录

状态（2026-12-17）：**项目负责人已决定公开发布权重（非商用研究预览）；三平台均已公开发布并通过匿名访问验证（详见 `reports/` 发布报告）。**

## A. 发布决定（负责人授权）

- [x] 2026-12-17，项目负责人（用户）决定：**目前公开权重，但不商用**；联系渠道使用 QQ 邮箱 **3176721439@qq.com**。用户目前没有公司，暂无商业商用计划。
- [x] 发布范围：权重 + 代码 + 文档，不含三份数据集原文。权重按 `LICENSE-WEIGHTS.md` 中的《非商业研究许可》提供：允许非商业研究、学习、评测和再分发（须附许可与声明）；**禁止商业使用**。
- [x] 发布口径：数据许可**未核实**、项目方未取得关于衍生权重再分发的明确书面授权；本次是知悉风险后的非商业研究发布，**不得宣称“已清权”**。保留停止分发/删除/更新路径。
- [x] 商用入口：须先联系 3176721439@qq.com 取得项目方书面许可，并另行取得数据集权利人的必要许可。

## B. 发布包维修与文档更新（已完成）

- [x] 定位统一：**359M Emotion Encoder / Probe v0.1（研究预览）**；`organ_infer.py`/`organ_v1.pt`/Emotion Organ 仅作历史文件名/曾用名；不以“情感器官”作能力宣称。
- [x] 修正 7.7pp：S1 frozen probe 相对字袋是 +7.7pp acc / +8.6pp macro-F1；主模型 `organ_v1` clean vs 字袋约 +10.6pp acc / +12.5pp macro-F1（近似）。
- [x] intensity：公平期望基线 0.1092 vs head 0.1111（没赢）；6 类/intensity 仅 `--experimental-six` 实验；状态反射阴性/不稳、S4 n=1 与 24/24 饱和不作证据、长叙事脆弱、weibo4 跨域 .4833 均已写入。
- [x] 文档状态改为“已公开发布 · 非商用研究预览”；`README.md`、`README_EN.md`、`MODEL_CARD.md`、`TECHNICAL_REPORT.md`、`THIRD_PARTY_DATA_NOTICE.md`、`LICENSE-WEIGHTS.md`、`NOTICE`、本文件已同步发布决定与联系邮箱。
- [x] `LICENSE`（自有代码 Apache-2.0）与 `requirements.txt`；权重不在 Apache-2.0 范围内。
- [x] `organ_infer.py` 自包含：只读包内资源（`emo160/`、`configs/model_config.json`、`tokenizer/bpe32k.json`、`emo_organ/`）。
- [x] 默认 5 类；`--experimental-six` 才加载实验头；把发布包复制到干净目录、全新 CPU venv 跑 `--file examples_input.txt`，5 条输出与 `examples_outputs.json` 完全一致，CUDA 单条通过（2026-12-17）。
- [x] `SHA256SUMS.txt` 使用包内相对路径并已按最终文档重生成、逐文件验证；发布包不含旧上传脚本/日志/token/开发机路径/`__pycache__`。
- [x] 旧上传脚本与旧日志仍在同级 `emo_organ_release_archive/`，不进发布包。

## C. 远程公开发布（已完成，2026-12-17）

- [x] Hugging Face `evening-q/emotion-encoder-359m`：由旧私仓 `emotion-organ-359m` 改名，替换为最终发布包，设为 public；model card 元数据为 `license: other` + 非商业研究许可链接。旧地址自动跳转新仓。
- [x] ModelScope `eveningQ/emotion-encoder-359m`：新建并上传最终发布包，设为 public；许可元数据 `other`（非商用），描述写入联系邮箱。旧私仓 `eveningQ/emotion-organ-359m` 未删除（仅作历史留档）。
- [x] GitHub `evening-q/emotion-encoder-359m`：新建**干净 release 仓 / 单提交**，含代码、文档、配置、词表、实验头与示例；不含 1.6GB 主权重 `organ_v1.pt`（权重看 HF/ModelScope）；`evening-q/emo160` 开发仓仍为 private。
- [x] 三个平台匿名（未登录）可见性、README/许可/邮箱展示与权重下载测试通过；权重与校验和逐项匹配（详见 `reports/` 发布报告）。
- [x] 发布结果写入 `reports/` 并同步开发仓（不推权重）。

## D. 发布页不得改口的话

1. 主结果只用 `organ_v1` clean test（n=2,866）acc .7477 / macro-F1 .7246；全 test .7530/.7289 仅附注。
2. `organ_v1` 对字袋约 +10.6pp acc / +12.5pp macro-F1（近似）；7.7pp 是 S1 frozen probe 的数，不是主模型。
3. V/A 是离散类别概率 × `va_map.json` 原型，不是人类连续盲评；intensity 没赢公平基线 .1092；confidence 过自信且主模型未校准。
4. 跨域 weibo4 acc .4833，不能称跨域可用；长叙事没有系统评测，早期 6 类曾把 60 字小奶猫叙事判 neutral .996。
5. S4 的 n=1 只是演示；24/24 是提示线索/任务饱和，不作证据。状态反射实验当前 b≈0 且不稳，不可称“器官已验证 / 情绪驱动生成”。
6. 数据许可未核实：SMP2020 未找到许可条款、LCCC 口径冲突、weibo4 来源不明；不得称“已清权”。权重仅限非商用研究用途，联系邮箱 3176721439@qq.com。
