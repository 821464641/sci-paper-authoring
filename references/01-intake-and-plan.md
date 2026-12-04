# 01 · P0 澄清与 P1 规划

## P0 Intake：提问，不猜测

启动时先建 `intake.md`，把"已知"与"未知"分列。**未知项必须逐条向用户提问**；用户未答的项标 `open`，不得用默认值假装已知。

### 必问项（缺一不可动笔）

| # | 问题 | 为什么必须问 |
|---|---|---|
| 1 | 目标期刊/会议？投稿类型（regular/letter/short）？ | 决定结构、字数、参考文献风格、图表数量 |
| 2 | 用一句话说本文的贡献（不是主题）？ | 没有贡献陈述，后面所有章节都无法对齐 |
| 3 | 最核心的 2–3 个 claim 是什么？各自证据是什么？ | 决定 claims.csv 与实验缺口 |
| 4 | 与最近 3 篇工作的差异？ | novelty 表述的基础；不问你就会编 |
| 5 | 数据、图表、代码是否已就绪？在哪？ | 决定哪些 claim 只能标 unsupported |
| 6 | 语言：英文 / 中文 / 双语？ | 双语触发 P-ID 对齐与双份预算 |
| 7 | 稿件形态：LaTeX / Word / Markdown？模板在哪？ | 决定 L0 解析器 |
| 8 | 截稿时间与当前阶段（空白/初稿/大修/小修）？ | 决定从哪一阶段进入 |

### 选问项（视情况）

- 是否已有合作者版本、需要合并？
- 是否有审稿意见（大修/小修）需要逐条回应？
- 图表由谁做、源文件格式（矢量/位图）？
- 是否需要 cover letter、highlights、graphical abstract？
- 是否有保密/embargo 限制？

### 不得猜的清单

- 目标期刊（不同期刊字数差一倍以上）。
- 贡献与 novelty（编造 novelty 是最严重的失误）。
- 数据口径（均值？中位数？CI 方法？样本量？）。
- 作者顺序与贡献。
- 是否已有伦理审批/数据授权。

### intake.md 模板

```markdown
# Intake
- target_venue: <期刊/会议，未知则写 open>
- paper_type: <regular/letter/short>
- one_sentence_contribution: <未知则写 open>
- core_claims: [C1, C2, C3]
- nearest_works: [<3 篇，未知则 open>]
- artifacts_ready: {data: yes/no, figures: yes/no, code: yes/no}
- lang: en | zh | both
- format: tex | docx | md
- stage: blank | draft | major-revision | minor-revision
- deadline: <日期>

## unknowns
| # | 未知项 | 已向用户提问 | 用户答复 | 状态 |
|---|---|---|---|---|
| 1 | 目标期刊 | yes | <答复> | resolved/open |

## constraints
- 字数上限：
- 图表上限：
- 参考文献风格：
- 保密要求：
```

**Gate P0**：`unknowns` 表中没有 `open` 项，或用户明确同意按 `open` 继续并承担风险（记 waiver）。

## P1 Plan：把"写好"变成可检验的验收标准

`plan.md` 必须包含五块：贡献陈述、章节预算、验收标准、风险登记、判定器分工。

### 贡献陈述（三句式）

```
问题：<领域通行做法在本场景下失效的具体机制>
做法：<我们做了什么，一句话>
证据：<最强的一个数字或对照结果>
```

禁止："我们提出了一种新颖的…"（无信息）。

### 章节字数预算

按目标期刊总字数分配，写死上限（脚本会检查 ±20%）：

| 章节 | 占比 | 预算字数 | 允许上限 |
|---|---|---|---|
| Abstract | 5% | | ×1.1 |
| Introduction | 20% | | ×1.2 |
| Method | 25% | | ×1.2 |
| Results | 30% | | ×1.2 |
| Discussion | 15% | | ×1.2 |
| Conclusion | 5% | | ×1.1 |

（比例按期刊调整；Letter 类压缩 Introduction 与 Discussion。）

### 验收标准：可观测，不可观测的不写

| 坏标准 | 好标准 |
|---|---|
| 引言要写得有说服力 | 引言 P1 末句含靶子句；P3 含缺口链三步；贡献列表 3 条且每条对应 C1–C3 |
| 结果要充分 | 每个 claim 至少 1 个 number_id 与 1 个 figure/table 引用 |
| 语言要地道 | 术语全部命中 glossary 首选词；无 R-PROSE 规则命中 |
| 讨论要深刻 | 讨论首段含最重要发现 + 数字 + 归因；局限 ≥2 条且各配对策 |

### 风险登记

| 风险 | 概率 | 影响 | 对策 |
|---|---|---|---|
| 核心 claim 缺对照实验 | 高 | blocker | 补 baseline 或降级为 limitation |
| 引用未核实 | 中 | major | P5 抽查 ≥20% DOI |
| 双语版本分叉 | 中 | major | P-ID 对齐 + 数字账本单一来源 |

### 判定器分工

明确写：哪些检查交给脚本（L0–L2），哪些交给独立 critic（L3），哪些留给用户（L4）。示例：

```yaml
oracle_split:
  script: [compile, bib_parse, numbers, citations, glossary, structure, prose]
  critic: [argument_strength, novelty_wording, hedging, section_flow]
  human: [importance, novelty_validity, experiment_design, venue_fit]
```

**Gate P1**：验收标准每条都能被脚本或 critic 检验；每个高风险项有对策；用户确认预算与分工。
