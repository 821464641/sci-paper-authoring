# sci-paper-authoring

> 一个给 LLM 用的科技论文写作流程：**把"写得好"拆成可检验的账本、可执行的检查、和必须独立的批评者。**
>
> An executable authoring workflow for scientific manuscripts (control / robotics / aerospace), English + Chinese, LaTeX / Word.

- 适用：控制、机器人、航空航天等工程学科；中英双语；`.tex` + `.bib` 或 `.docx`
- 不适用：创意写作、纯理论数学证明、需要联网核验的文献综述（脚本不联网）
- 形态：一个 [DeepSeek Harness](https://github.com/) 的 skill（`SKILL.md` + `references/` + `scripts/` + `tests/`），纯 Python 标准库，无依赖

---

## 目录

1. [它解决什么问题](#1-它解决什么问题)
2. [为什么 coding 和 writing 在 LLM 里不一样](#2-为什么-coding-和-writing-在-llm-里不一样)
3. [它怎么补偿](#3-它怎么补偿)
4. [安装](#4-安装)
5. [10 分钟上手](#5-10-分钟上手)
6. [七阶段流程](#6-七阶段流程)
7. [三种日常用法](#7-三种日常用法)
8. [脚本能查什么](#8-脚本能查什么)
9. [目录结构](#9-目录结构)
10. [已知边界](#10-已知边界)
11. [设计与取舍](#11-设计与取舍)
12. [验证与测试](#12-验证与测试)
13. [许可](#13-许可)

---

## 1. 它解决什么问题

LLM 写论文的失败，很少是"句子不通"，多半是结构性的：

| 失败 | 典型表现 | 根因 |
|---|---|---|
| 引用幻觉 | 编一条不存在的 DOI，或引用不支持该句 | 没有廉价、独立的判定器 |
| 数字漂移 | 摘要 42%，结果节 38%，中文版 35% | 没有单一来源，写到后面忘了前面 |
| 术语漂移 | aerial manipulator / flying arm / UAV manipulator 混用 | 没有术语表 |
| 注水 | 长度膨胀、堆小标题、空泛排比、形容词无证据 | 奖励信号是"看起来专业" |
| 自评失真 | 让模型自己检查，它说"整体不错" | 批评者与生成者同源，盲区重叠 |
| 论证断裂 | 结果推不出结论，局限只是摆设 | 没有 claim–evidence 绑定 |

这个 skill 不试图让模型"更努力地写"，而是把上面每一项变成**流程里必须过的一道检查**。

## 2. 为什么 coding 和 writing 在 LLM 里不一样

这是本 skill 全部设计的出发点。差别不在"输出代码还是输出文字"，而在三个结构性不对称。

### 2.1 判定器不对称（最根本）

代码有编译器、类型检查、单元测试：**廉价、外生、即时、可定位**。写作没有等价物。

| 判定器 | 成本 | 可靠性 | 与生成器的独立性 |
|---|---|---|---|
| 编译器 / 类型检查 | 极低 | 高（只覆盖形式） | 高 |
| 单元测试 / CI | 低 | 中高（覆盖不全） | 高 |
| 人类专家评审 | 高 | 中（评审者间一致性低） | 高 |
| LLM judge / rubric | 低 | 中低（有系统性偏置） | **低（同源）** |
| 模型自评 | 零 | 低 | 无 |

代码同时拿到了"廉价 + 基本可靠 + 独立"这三样东西。写作一样都没有。

关键在**外生性**：测试由人写、由 CI 跑，不随模型策略变化，模型不能靠"变得更会说话"改变测试结果。而写作的判定器（人类偏好、LLM judge、rubric）是**内生的**——它会随策略一起漂移，于是模型学会的是讨好判定器的偏置，而不是真的写得更好。

### 2.2 表示不对称

| | 代码 | 自然语言 |
|---|---|---|
| 合法性约束 | 强（语法、类型、作用域） | 极弱（几乎任何序列都合法） |
| 正确性结构 | 组合式：局部正确可独立验证 | 整体式：局部好不等于整体好 |
| 错误形态 | 离散、可复现、可定位（行号） | 连续、难复现、难定位 |
| 冗余度 | 低 | 高 |

代码的正确解被语法和类型大幅剪枝；写作的"合法"几乎是全集，质量差异藏在分布的长尾里。

### 2.3 评价不对称

代码是单点真值（pass/fail），写作是分布性偏好（pairwise、读者依赖、评审者间方差大）。LLM-as-judge 把评价成本降下来了，但引入长度偏置、位置偏置、自我偏好——所以"用 LLM 打分"本身不是 oracle，只是另一个可被利用的代理指标。

### 2.4 一个更有解释力的模型：可验证性连续谱

coding 和 writing 不是两类任务，而是两个连续维度上的两个角落：

| | 高形式化约束 | 低形式化约束 |
|---|---|---|
| **高可验证性** | 算法题、单测、编译 | 技术文档的代码示例、引用核查、数据一致性 |
| **低可验证性** | 架构/API 设计、命名、重构方案 | 论文论证、创意写作、政策建议 |

横轴决定"能不能自动判对错"，纵轴决定"解空间被剪掉多少"。传统二分只是左上角 vs 右下角。

这张表解释了两件反直觉的事：

- coding 里的"代码审查、重构、命名"落在低可验证角，判断标准和写论文一样依赖品味；
- 技术写作里的"引用、数字、代码示例、术语表"落在高可验证角，可以像测试一样被机器检查。

所以真正可工程化的，不是"把写作变成代码"，而是**把写作中本来就可验证的那部分抽出来，交给脚本；把不可验证的那部分，明确交给人**。这就是本 skill 的第一性原理。

## 3. 它怎么补偿

| 缺陷 | 补偿机制 | 落地 |
|---|---|---|
| D1 没有独立判定器 | **判定器阶梯 L0–L4** | 脚本判 L1–L2，rubric + 独立 critic 判 L3，重要性留给人 L4；**L0/L1 不过不许进 L3** |
| D2 批评者与生成者同源 | **信息隔离 + 角色分离 + 冷读降级** | critic 只拿白名单（正文/账本/outline/rubric），禁止 `subagent_fork`；同上下文自评判 `none`，不计入 |
| D3 奖励黑客 | **反 hack 硬规则 + 减法关卡** | 空泛开头、无信息句、堆列表、无证据形容词、超预算、跨节重复、数字/引用未登记 |
| D4 长程漂移 | **五个外生账本** | claims / citations / numbers / glossary / outline，每段一个 P-ID，边写边登记 |

核心工程手段是**账本**：把"模型应该记住的东西"外化成 CSV，每阶段从账本重建上下文，而不是从聊天记录里回忆。冲突时以数据文件 > 账本 > 正文为准。

## 4. 安装

### 方式一：复制目录（最简单）

```bash
git clone https://github.com/821464641/sci-paper-authoring.git
cp -R sci-paper-authoring ~/.dsh/skills/sci-paper-authoring
```

Windows PowerShell：

```powershell
git clone https://github.com/821464641/sci-paper-authoring.git
Copy-Item -Recurse .\sci-paper-authoring "$env:USERPROFILE\.dsh\skills\sci-paper-authoring"
```

或直接用仓库里的脚本：

```bash
./install.sh              # 默认装到 ~/.dsh/skills/sci-paper-authoring
./install.sh /custom/dir  # 指定目录
```

```powershell
.\install.ps1             # 默认装到 %USERPROFILE%\.dsh\skills\sci-paper-authoring
```

装完重开会话，`sci-paper-authoring` 会出现在可用技能列表里。**不需要装任何 Python 包**，脚本只用标准库（Python 3.11+）。

### 方式二：直接在本仓库里用

```bash
python scripts/scribe_init.py --project ./paper --lang both --target tex
```

（`scripts/` 相对仓库根目录解析。）

## 5. 10 分钟上手

### 第 1 步：建工程

```bash
python scripts/scribe_init.py --project ./paper --lang both --target tex --total 8000
```

生成：

```
paper/
├── intake.md          # P0：必答问题与未知项
├── plan.md            # P1：贡献、预算、验收标准、风险
├── outline.md         # P2：每节 purpose / reader_question / target_claims / 预算
├── ledgers/
│   ├── claims.csv
│   ├── citations.csv
│   ├── numbers.csv
│   └── glossary.csv
├── manuscript/
└── reports/
```

### 第 2 步：填 intake（P0）

打开 `intake.md`，回答 8 个问题：目标期刊、一句话贡献、核心 claim 与证据、最近 3 篇工作的差异、数据/图表/代码是否就绪、语言、格式、截稿时间。答不上来的写 `open`，**不要编**。

### 第 3 步：填 outline 与账本（P2）

`outline.md` 每节四件事：这一节回答读者的什么问题（`reader_question`）、支撑哪些 claim、多少字、当前状态。`claims.csv` 里先把核心断言列出来，没证据的标 `unsupported`——这就是你的补实验清单。

### 第 4 步：写正文并打 P-ID（P3）

每段前加锚点，脚本靠它定位：

```latex
% [P-012]
This section reports the tracking error under wind disturbance.
```

```markdown
<!-- [P-012] -->
This section reports the tracking error under wind disturbance.
```

Word：段首插入隐藏文字 `[P-012]`，或书签名 `P012`。

边写边登记：新数字进 `numbers.csv`、新引用进 `citations.csv`、新术语进 `glossary.csv`。**不要写完再补账**——事后补账会迁就正文，漂移就藏进去了。

### 第 5 步：跑检查

```bash
python scripts/scribe_check.py --project ./paper --strict
```

- `0`：通过
- `1`：只有 minor（不阻断）
- `2`：有 blocker，或 `--strict` 下有 major

### 第 6 步：独立评审（P4）

起一个**新上下文**的 critic（不同会话 / `subagent`），只给它正文、账本、outline、`assets/rubric.md`，不给作者推理。要求它输出 9 字段 findings：`finding_id / rule / dimension / severity / locus / evidence / fix / disproof / source`。

### 第 7 步：投稿前门禁（P6）

```bash
python scripts/scribe_check.py --project ./paper --gate
```

校验 P4 产物是否齐全、findings 是否合规、findings 的 `locus` 是否真实存在、independence 等级。再对照 `assets/submission_checklist.md` 过一遍。

## 6. 七阶段流程

| 阶段 | 名称 | 产物 | Gate 通过条件 |
|---|---|---|---|
| P0 | Intake & Clarify | `intake.md` | 未知项全部已提问；没有一条是猜的 |
| P1 | Plan | `plan.md` | 验收标准可检验；高风险项有对策 |
| P2 | Skeleton | `outline.md` + 四账本 | 每节有 reader_question 与 target_claims；高风险 claim 有证据或标 unsupported |
| P3 | Draft | 正文 + 账本 | 每段有 P-ID；无未登记数字/引用；字数在预算内 |
| P4 | Adversarial Review | `findings.jsonl` + `decision_log.md` | ≥1 个独立 critic；findings 可定位、可反驳、有 fix |
| P5 | Revise & Audit | 修订稿 + `reports/check_*.json` | 无 blocker/major；refuted findings 有证据 |
| P6 | Final Gate | `gate_report.md` | 清单全过；编译通过；`--gate` 无 blocker/major |

**每阶段结束会停下来等你确认**。可以回三种话：确认 / 改某处 / 跳过并记 waiver。

## 7. 三种日常用法

### A. 从零写一篇

1. 告诉它：目标期刊、一句话贡献、数据路径、最近 3 篇工作。
2. 它按 P0 问你 8 个问题，答完生成 `intake.md`。
3. 逐阶段确认 `plan.md` → `outline.md` → 分节初稿。
4. P4 起独立 critic，你逐条裁决 accept / refute。
5. P5 修订 + 跑脚本；P6 终检。

建议**一节一节写**（摘要 → 引言 → 方法 → 结果 → 讨论），不要一次让它生成全文。

### B. 已有稿要改 / 投稿前检查

```bash
python scripts/scribe_check.py --project ./paper --allow-partial
```

先拿"缺口清单"当诊断：缺哪些账本、哪些数字/引用没登记、哪些结构对不上。补账本 → 起 critic → 修订。已有稿不建议直接跳 P4，没有账本时 critic 只能凭感觉挑毛病。

### C. 局部任务

| 你说 | 做什么 | 得到 |
|---|---|---|
| 只查引用和数字 | `--allow-partial` | 缺口清单 + JSON 报告 |
| 只审某一节 | 起一个 critic，白名单只给该节 | 该节 findings |
| 中英同步检查 | 放好两版文件后 `--strict` | P-ID / 数字不一致清单 |
| 改完想知道有没有变好 | 再跑一次 `--strict`，对比 `reports/check_*.json` | 前后差异 |

## 8. 脚本能查什么

`scripts/scribe_check.py` 目前实现 **25 条规则**：

**引用**
- 正文引用了但账本没有（blocker）
- 账本有但从未引用（minor）
- 未核实 / `verified=yes` 却没有 DOI（minor / major）
- 没有绑定任何 claim（major）
- `.bib` 里没有这个 key（blocker）
- `used_in` 指向的那一段里其实没有这条引用（major）

**数字**
- 正文数字未登记（blocker）
- 单位与账本不符，如账本 `42 mm`、正文 `42%`（major）
- claim 文本里的数字未登记（major）
- `used_in` 指向的段落里找不到这个数字（major）

**术语**
- 使用了 `forbidden_variants` 里的变体（中英都查，major）
- `first_use` 指向不存在的段（major）

**结构**
- 章节与 outline 不匹配（blocker）
- 某节没有 `reader_question`（blocker）
- 有整节没有 P-ID，导致该节数字/引用逃过检查（major）
- `\ref` / `\label` 不配对，或图/表 label 从未被引用（major）

**文风 / 反注水**
- 摘要以"随着…的发展 / In recent years"开头（major）
- 连续 3 句无具体信息（仅摘要/引言/讨论/结论，minor）
- 4 条以上且平均每条 ≤5 词的碎片列表（minor）
- 无证据的形容词断言（中英都查，排除 `robust control` 这类技术搭配，major）
- 单节超预算 120%（摘要另有 180 词下限，major）
- 跨节近似重复句（major）

**双语**
- 中英 P-ID 不对齐（blocker）
- 同一段中英数字/单位不一致（blocker）

**工作流门禁（`--gate`）**
- 缺 `intake.md` / `plan.md` / `outline.md` / `findings.jsonl` / `decision_log.md`（blocker）
- findings 不是 9 字段合法 JSON、`finding_id` 重复、`dimension` 不在 A1–A9、`rule` 格式错、`locus` 不存在、`fix`/`disproof` 为空（blocker）
- `independence=none`（blocker）；`degraded` 且无 waiver（minor）

数字检查覆盖带单位、百分号、`\SI{}{}`/`\qty{}{}`、全角数字、中文"百分之"、科学计数法，以及 `trials / trajectories / seeds / baselines / 条 / 次` 等计数词。**未跟计量词的整数**（如 `12 experiments`）不自动判，需人工抽查。

## 9. 目录结构

```
sci-paper-authoring/
├── SKILL.md                    # 主协议：铁律、路由、七阶段、多智能体、脚本用法
├── references/
│   ├── 00-oracle-ladder.md     # 判定器阶梯 L0–L4 与分配程序
│   ├── 01-intake-and-plan.md   # P0 提问清单 / P1 计划模板
│   ├── 02-ledgers.md           # 五个账本、P-ID、findings schema、规则表
│   ├── 03-drafting-rules.md    # 分章节写作法则（中英语体、hedging、反模式）
│   ├── 04-adversarial-review.md# 独立批评者协议、rubric、仲裁
│   ├── 05-consistency-bilingual-format.md  # 一致性、双语、LaTeX/docx 工程
│   └── 06-final-gate.md        # 投稿前终检
├── assets/
│   ├── rubric.md               # A1–A9 评分锚点
│   ├── plan_template.md
│   └── submission_checklist.md
├── scripts/
│   ├── _common.py              # 解析器（tex/md/docx）、数字/引用抽取、报告
│   ├── scribe_init.py          # 建工程骨架
│   └── scribe_check.py         # 25 条规则 + --gate / --allow-partial
├── tests/
│   ├── run_tests.py            # 回归测试入口
│   ├── expected_findings.md    # 植入缺陷清单
│   └── fixtures/               # sample-paper（14 类缺陷）、clean-paper ×2
└── docs/
    ├── coding-vs-writing.md    # 详细版：判定器、表示、评价三个不对称
    └── design-notes.md         # 设计取舍与已知失效模式
```

## 10. 已知边界

**它做不到的：**

- 判断贡献是否重要、novelty 是否成立、实验设计是否有效——这些标 `human-judgment`，脚本不裁决。
- 替代 LaTeX 编译、Word 域更新、DOI 联网核验。**编译是 L0 的唯一证据**，必须 `latexmk` 或人工确认。
- 保证论文写得好。它管的是"不犯机械错误 + 论证有账 + 有人独立挑刺"，不管品味。
- 证明 critic 真的独立。`--gate` 只验产物形状；真实性靠 canary、`inputs_read` 比对、换模型，需人工抽检。
- 读 Word 的页眉/页脚/批注；双语只比较数字与单位，不比较引用/术语/hedging。

**已知假阳性控制**：技术搭配（`robust control`、`有效载荷`）、贡献列表（前有 "contributions"）、统计常量（`95% CI`、`p < 0.05`）都有豁免规则；`clean-paper-2` 夹具专门覆盖这些情况。

## 11. 设计与取舍

- **不做加权总分**。rubric 只看短板：任一维 = 1 就是 blocker。加权分是 rubric gaming 最直接的通道。
- **账本先行**。正文与账本冲突时改正文，不改账本；改数据文件要在 `decision_log.md` 记录。
- **L0/L1 阻断 L3**。不给一份自相矛盾的稿子打文采分。
- **critic 只诊断不改写**。改写会引入新的作者推理，破坏下一轮独立性。
- **minor 不阻断**。区分"必须修"与"记下来"，否则流程会被噪音淹没。
- **`--gate` 只验形状**。这是设计边界，不是漏洞：真实性必须由人抽检，声明写在 SKILL.md 与 06。

## 12. 验证与测试

```bash
python tests/run_tests.py
```

- `sample-paper`：中英双语、植入 14 类缺陷（空泛开头、数字不一致、术语漂移、引用幻觉、无证据形容词、超预算、跨节重复、双语不对齐等），**14/14 全部检出**。
- `clean-paper` / `clean-paper-2`：**0 findings**，后者专门覆盖假阳性场景。
- `docx smoke`：自动生成含书签与行内锚点的 `.docx`，期望 0 findings。
- 两轮独立审核（结构可执行性审计 + 敌对 red team），共 3 次复检：初判 FAIL → 修复 → CONDITIONAL → 修复 → **PASS（残余风险已记录）**。

## 13. 许可

MIT。见 [LICENSE](LICENSE)。

---

**一句话**：coding 快，是因为它有便宜、外生、独立的判定器；写作慢，缺的不是表达力，是同样品质的判定器。这个 skill 把写作里**本来就可验证的那部分**（引用、数字、术语、结构、格式、双语一致性）做成脚本，把**不可验证的那部分**（重要性、品味、novelty）显式交还给人，中间用账本和独立批评者把它们隔开。
