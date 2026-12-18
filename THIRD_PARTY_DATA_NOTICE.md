# 第三方数据与许可证据声明

> 核查日期：2026-12-17。状态：**许可未核实；按非商用研究预览公开（2026-12-17 项目负责人决定）**。本文件不构成法律意见，只记录实际查到的证据与尚不确定的地方；不能把“没查到许可”写成“已获许可”，也不能把自家旧报告的转述当作官方许可原文。
>
> 本发布候选包**不包含三份数据集原文**；但 `organ_v1.pt`、`s3_intensity_head.pt`、`s3_norm.npz` 等含由这些数据训练/统计得到的参数，`va_map.json` 为原型映射，**不等于这些数据的权利问题与权重无关**。

## 状态总表

| 数据 | 用途 | 已找到的许可证据 | 结论 |
|---|---|---|---|
| SMP2020-EWECT | 主模型 5 类训练 + 评测；冻结探针训练 | 官方页与本地镜像均未见许可条款；`xiaomindog` 仓库 `license: null` | **无明确许可依据**；衍生权重再分发/商用待确认 |
| qwen1800_v3（LCCC-base 文本经 Qwen 弱标注） | 6 类 + intensity 实验头训练/评测 | HF `thu-coai/lccc` 与 GitHub `thu-coai/CDial-GPT` 标 MIT；但本地实际来源 ModelScope `OmniData/LCCC` 元数据标 `LCCC Custom` | **许可口径冲突**；弱标注/派生权重授权未明 |
| weibo4（simplifyweibo_4_moods） | 仅跨域测试（3 类，3,000 条） | 上游 `SophonPlus/ChineseNlpCorpus` `license: null`、无 LICENSE；其 `intro.ipynb` 称来源/作者不详；HF 镜像 `dirtycomputer/simplifyweibo_4_moods` 无 license/README | **来源不明、未找到许可** |

所有三份数据都来自社交媒体文本，底层微博用户内容的授权/个人信息合规未逐条确认；不能称“已清权”。

## 1. SMP2020-EWECT

- 本地来源：项目开发记录 `pubdata_smp2020.py:3,27,83-84,121-124`（不在本发布包内）。脚本从 `xiaomindog/smp2020-ewect-baseline` 取 `SMP/train/{usual,virus}_train.json`（共 36,374 行，另存 `pubdata\smp2020.zip`）。
- 本地快照 `pubdata\smp2020\smp2020-ewect-baseline-master` 的 README 仅 219 字节，只链接到官方页；**无 LICENSE、无许可正文**。GitHub API 查 `xiaomindog/smp2020-ewect-baseline` 返回 `license: null`。
- 官方页 <https://smp2020ewect.github.io/> 于 2026-12-17 全文检查：无 `license / 授权 / 再分发 / 商用` 条款；只写主办方、哈工大 SCIR 提供标注数据、原始数据源自新浪微博（微热点），以及网盘下载与参赛要求。**没有找到学术/商业使用或再分发许可**。
- 旁证（非官方，仅作线索）：HADQAET README、arXiv:2510.16686 与该数据集“无许可信息/无使用与分发条款”的说法一致。
- **更正**：旧版 `README.md`、`RELEASE_CHECKLIST.md` 及 `reports\P1.10-11:35`、`P1.10-12:44`、`pubdata_smp2020.py:122` 曾写“原许可写明仅研究用途、不得商用”，但**没有附原文或来源，是未核实的自家转述；现撤回**。
- 未决：向哈工大 SCIR / 微热点 / 评测组委会取得关于数据、微调权重及再分发的书面说明；**截至 2026-12-17 发布日未取得书面答复。** 项目负责人已知悉此情况并决定按非商用研究预览公开（见文末发布处置）。

## 2. qwen1800_v3 / LCCC-base 与 Qwen 弱标注

- 本地生成记录：项目开发记录 `emo_corpus_qwen1800/交付说明.md:24,36-39` 与 `build_dataset.py:7-8`（不在本发布包内）：文本来自 LCCC-base（thu-coai/CDial-GPT；实际下载自 ModelScope 镜像 `OmniData/LCCC` 的 `LCCC-base_train.json`），标签由 Qwen 弱标注。1,800 条（后续分为 1,258 / 271 / 271）。
- 本地交付说明写“数据集仓库 MIT”，同时自述“底层微博用户内容未逐条取得商用授权”。
- 外部核实（2026-12-17）：
  - Hugging Face [thu-coai/lccc](https://huggingface.co/datasets/thu-coai/lccc) card 标 `license: mit`，正文为 MIT 标准文本（Copyright (c) 2020 lemon234071）。
  - GitHub [thu-coai/CDial-GPT](https://github.com/thu-coai/CDial-GPT) API 与 LICENSE 为 MIT。
  - 但本地实际来源 [ModelScope OmniData/LCCC](https://www.modelscope.cn/datasets/OmniData/LCCC) API 元数据为 `license: ["LCCC Custom"]`、`License: [LCCC Custom]`，无全文。→ **两处口径不一致；MIT 是否覆盖数据本体、是否延伸至 Qwen 弱标注产物及派生权重未说明。**
- Qwen 作弱标注器的输出使用条款也需另行核对；我们没有取得对 qwen1800 标注或派生模型的书面授权。
- 未决：向 thu-coai / OmniData / Qwen 供应方确认许可证冲突、数据本体范围和派生权重权利；截至发布日未确认。6 类/intensity 实验头随包按同一非商业研究许可公开，仅作实验项。

## 3. weibo4 / simplifyweibo_4_moods

- 本地来源：项目开发记录 `pubdata_weibo4moods.py:1-5,105-106`（不在本发布包内）；经 hf-mirror 下载 `dirtycomputer/simplifyweibo_4_moods` 的 71,307,558 字节 CSV。项目仅用作跨域测试（3 类均衡 3,000 条，acc 0.4833），**未用作主模型/实验头训练**。
- 本地脚本注释曾称“原始出处标 MIT 系，商用请再核原文”，但无许可原文；数据 JSONL 的 `license` 字段也自述“底层微博用户内容未逐条授权”。
- 外部核实：
  - [SophonPlus/ChineseNlpCorpus](https://github.com/SophonPlus/ChineseNlpCorpus) API 返回 `license: null`，根目录无 LICENSE。
  - 其 `datasets/simplifyweibo_4_moods/intro.ipynb` 写：来源新浪微博；原数据集来自 CSDN 下载《微博情感分析数据集》，“网上搜集，具体作者、来源不详”；**没有 MIT 或授权表述**。
  - [dirtycomputer/simplifyweibo_4_moods](https://huggingface.co/datasets/dirtycomputer/simplifyweibo_4_moods) API 无 license 字段，无 README/LICENSE；其 CSV 大小与本地一致。
- → “MIT 系/允许商用”只见于本地注释或第三方聚合站，不能采信。截至发布日仍未明；本包不随包分发 weibo4 原文，也不能说只用来评测就清除了风险（评测结果/数字仍披露，但不发数据）。

## 发布处置决定（2026-12-17）

1. 项目负责人（用户）决定：在**未取得数据集关于衍生权重再分发的书面授权、许可仍未核实**的情况下，现在公开权重；**仅限非商业用途**。用户原话：“目前公开权重，但是不商用，写qq邮箱作为联系渠道即可，我还没有公司，想商用也用不了”。
2. 公开范围：权重、代码、技术报告与文档；**不包含三份数据集的原文或逐条标签**。联系邮箱 **3176721439@qq.com**。
3. 许可条款见 `LICENSE-WEIGHTS.md`：仅限非商业研究、学习与评测；不得商用；再分发须附带许可与声明；保留停止分发/更新/删除的路径。
4. 对外口径：**不得宣称“已清权”**；准确说法是“非商用研究预览，数据许可未核实，项目方未取得明确书面授权”。这是项目方在知悉风险后的发布决定，不是法律确认或权利人许可。
5. 后续若商用：须另行取得项目方书面许可及数据集权利人必要许可；也可选择用许可清晰的语料重训。澄清算仍可补做，收到权利人要求时项目方停止分发或删除。

## 本包与第三方数据的关系

- 不包含 SMP2020、LCCC/qwen1800_v3、weibo4 的原始数据文本或逐条标签。
- `examples_input.txt` 为本项目手写的 5 条示例句子；`examples_outputs.json` 是对这 5 条示例的模型输出，不是数据集样本。
- `TECHNICAL_REPORT.md` 报告的是聚合指标与实验结论；引用数据集名称、数量和结果不表示获得其再分发许可。
- 底座 `E3_350m_3b` 的预训练语料/权利状态不在本次三份数据审计范围，尚未逐项核实；本项目不宣称底座语料已清权。
