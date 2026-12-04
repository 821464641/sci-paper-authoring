---
name: sci-paper-authoring
description: "Use when drafting, restructuring, revising, auditing, or pre-submission checking a science/engineering manuscript (control, robotics, aerospace) in English or Chinese, especially LaTeX (.tex+.bib) or Word (.docx). Covers claim–evidence ledgers, numbered-claim audits, anti-padding/anti-hallucination checks, independent adversarial review, bilingual EN/CN synchronization, and a gate-by-gate workflow that compensates for LLM writing failure modes. 触发：写论文、改论文、论文结构、摘要/引言/方法/结果/讨论、投稿前检查、中英双语同步、引用核对、审稿意见回应、LaTeX/docx 稿件。"
license: MIT
compatibility: "Python 3.11+ standard library only. Scripts are local, deterministic, no network/model calls. Optional: python-docx for richer .docx parsing, latexmk/pdflatex for compile checks."
metadata:
  version: "1.0.1"
  skill-author: lead
  verified-by: "2 independent adversarial reviewers; 3 fix rounds"
---

# Sci Paper Authoring

面向工程学科（控制 / 机器人 / 航空航天）科技论文的**全流程写作与修订**协议。核心不是"写得更努力"，而是用流程与工具补偿 LLM 写作的四个结构性缺陷。

## 0. 这个 skill 解决什么

| 缺陷 | 表现 | 本 skill 的补偿 |
|---|---|---|
| D1 无独立 oracle | 好/坏无法判定，只能靠模型自评 | 判定器阶梯 L0–L4；能机器判的交给脚本，L4 只留给人 |
| D2 批评者同源 | 自评退化为自我确认，盲区重叠 | 角色分离 + 信息隔离 + 冷读降级协议 + 跨模型 |
| D3 奖励黑客 | 长度膨胀、标题堆砌、空泛排比、谄媚、引用幻觉 | 反 hack 硬规则、减法关卡、账本强制登记 |
| D4 长程漂移 | 前后矛盾、术语漂移、数字不一致、论点稀释 | 五个外化账本；每阶段从账本重建，不靠记忆 |

**关键立场**：可验证性可以被工程制造出来，但制造出的判定器是内生的、会被策略榨取。所以能下放到脚本的绝不交给模型；只能人判的显式标 `human-judgment`，不假装可自动判定。

**与 review 类 skill 的分工**：本 skill 只做 authoring（起草、修订、审计、终检）。P4 的 critic 只服务于写作迭代，**不等同于同行评审**，不产出审稿意见、评分或编辑决定。需要正式审稿视角时，另行使用 `peer-review` / `ieee-reviewer` / `nature-reviewer`；不要用一个 skill 冒充另一个。

## 1. 铁律（违反即停）

1. **先澄清再动笔**。任何未知项写入 `intake.md` 并向用户提问；不得猜测目标期刊、贡献、数据口径。
2. **每个阶段结束停下等用户确认**。用户明确说"跳过"时，在 `decision_log.md` 记 `waiver`。
3. **L0/L1 未通过，禁止进入 L3**。不给自相矛盾的稿子打文采分。
4. **critic 不得与 drafter 同上下文**。同上下文自评不计入 P4 gate；无 subagent 能力时走冷读协议并标注 `independence: degraded`。
5. **每个数字、引用、术语必须有账本条目**。正文出现未登记项即 blocker。
6. **不得用"更努力"替代机制**。禁止为凑篇幅扩写；"删减"与"增补"同权。
7. **human-judgment 不外包给脚本**。重要性、品味、领域价值由人裁决。

## 2. 启动：先判定运行参数

开工前向用户确认（或用已有信息直接判定并复述）：

| 参数 | 取值 | 影响 |
|---|---|---|
| `gates` | `ask`（默认）/ `report` | ask：每阶段停；report：只出报告（仅测试/批量） |
| `target` | `tex` / `docx` / `md` | 决定 L0 解析器与格式检查 |
| `lang` | `en` / `zh` / `both` | both 时强制启用 P-ID 双语对齐 |
| `venue` | 期刊/会议名 | 决定字数预算、结构模板、参考文献风格 |
| `oracle` | `full` / `degraded` | 无 subagent 时降级为冷读 + 标注 |

## 2.5 任务路由（不要每次跑全流程）

| 用户请求 | 入口 | 最小产物 | 可跳过 |
|---|---|---|---|
| 从零写一篇 | P0 | intake → plan → outline → 初稿 | 无 |
| 已有初稿要改 | P0-lite | 诊断报告 + 修订稿 | P1/P2 |
| 只审某一节 | P4（单节） | findings | P1/P2/P3 |
| 只查引用/数字 | L1 | `scribe_check.py` 报告 | P1–P4 |
| 中英双语同步 | P5 | 对齐报告 + 修订 | P1–P4 |
| 投稿前终检 | P6 | gate report | P1–P4（若已有稿） |
| 审稿意见回应 | P0（意见解析） | response letter + 修订 | P1/P2 |

**轻量模式**：局部任务（单节、单表、单段）可跳过 P1/P2/P3，但 **L1 脚本检查与 P4 独立 critic 不可跳过**——它们正是补偿 D1/D2 的部分。跳过任何一项都要在 gate report 记 `waiver`。轻量模式跑 `scribe_check.py --allow-partial`：缺失的账本降为 minor，不阻断。

Gate 停等话术（固定格式，避免含糊）：

> 本阶段完成：`<产物路径>`。请确认三点：① `<验收项 1>`；② `<验收项 2>`；③ `<待定项>`。确认后进入 `<下一阶段>`，或指出要改的地方。

## 3. 七阶段流程

每阶段：动作 → 产物 → gate 清单 → 停等确认。详细协议见 `references/`。

### P0 Intake & Clarify
- 读用户材料，列出**未知项清单**（不猜）。
- 必问项：目标期刊、一句话贡献、核心 claim 与证据、与最近工作的差异、数据/图表是否齐备、语言与格式、截稿时间。
- 产物：`intake.md`（含 `unknowns:` 列表与每个未知项的提问记录）。
- Gate：未知项全部已提问；没有一条是被猜出来的。

### P1 Plan
- 写 `plan.md`：贡献陈述、章节字数预算、验收标准（可检验）、风险登记、判定器分工（哪些交给脚本、哪些交给人）。
- 验收标准必须写成"可观测"的形式，例：`每个 section 有 reader_question；所有数字可追到 numbers.csv；摘要首句不含空泛背景`。
- Gate：验收标准可检验；每个高风险项有对策。

### P2 Skeleton
- 建 `outline.md`：每节 `purpose / reader_question / target_claims / word_budget / status`。
- 初始化五个账本：`ledgers/claims.csv`、`citations.csv`、`numbers.csv`、`glossary.csv`，以及 `outline.md`。
- 标出哪些 claim 目前 `unsupported`——这是后续要补实验/补引用的清单。
- Gate：每个 section 有 reader_question 与 target_claims；高风险 claim 有 evidence 或显式标 unsupported。

### P3 Draft
- 按 `references/03-drafting-rules.md` 逐节起草。
- 每段带 P-ID：LaTeX `% [P-012]`、Markdown `<!-- [P-012] -->`、docx 段落书签。
- 边写边登记：新数字 → numbers.csv；新引用 → citations.csv；新术语 → glossary.csv；新 claim → claims.csv。
- **禁止**先写完再补账本（事后补账是漂移的来源）。
- Gate：无未登记数字/引用；每段有 P-ID；字数在预算内（±20%）。

### P4 Adversarial Review
- 起**独立 critic**（新上下文，最好不同模型），输入白名单：正文、rubric、账本、outline；**不含**作者推理与自评。
- critic 只诊断不改写；每条 finding 必须可定位、可反驳、给具体 fix。
- 连续 3 节零 finding 触发 `R-HUMAN-01` 复核。
- 产物：`findings.jsonl`。
- Gate：≥1 个独立 critic 完成；findings 无"总体不错"类空话；至少覆盖 rubric 全部维度。

### P5 Revise & Audit
- drafter 逐条处理 findings：accept → 改；refute → 在 `decision_log.md` 写证据。
- 跑脚本：`python scripts/scribe_check.py --project <dir> --strict`。
- 先修 L0（编译/bib/结构），再修 L1（账本/数字/术语），最后才做文字润色。
- Gate：L0/L1/L2 全绿；refuted findings 有证据；双语对齐（若 `lang=both`）。

### P6 Final Gate
- 按 `references/06-final-gate.md` 与 `assets/submission_checklist.md` 逐项过。
- 跑 `scribe_check.py --gate`：缺 P4 产物、findings 不合规、independence=none 都会拦下。
- 双语同步 diff、投稿信、图表源文件、数据可用性声明、作者贡献、利益冲突。
- Gate：清单全项通过；编译通过；无 blocker finding。

## 4. 多智能体协议（摘要）

| 角色 | 谁 | 能做什么 | 禁止 |
|---|---|---|---|
| drafter | subagent 或主 agent | 起草、按 findings 修订 | 自评打分、裁决自己的稿 |
| critic | **新上下文** subagent | 只诊断、给 fix | 改写正文、看作者推理 |
| verifier | 脚本 | 账本/结构/数字/引用检查 | 判断论证质量 |
| arbiter | 主 agent | 裁决 accept/reject/refute | 替代 critic 打分 |

起 critic 的最小调用（工具名按当前环境实际可用者为准）：

```
subagent(
  description="独立批评者",
  prompt="你是独立审稿人。只读以下文件，不得读取任何对话记录或作者自评：<artifact_paths>。按 <rubric_path> 逐维度打分并给 findings，格式见 <spec>。每条 finding 必须定位到 P-ID，给出可执行 fix。禁止使用赞美性开场。"
)
```

**独立性检查**：critic 的 prompt 里不得出现 drafter 的推理摘要；critic 与 drafter 同模型时必须新上下文；同上下文自评直接判 P4 不通过。**禁止用 `subagent_fork`**：它继承对话历史，等于把作者推理交给 critic；必须用 `subagent`。
无 subagent 能力时：产物写盘 → 以"陌生审稿人"身份重读 → 标注 `independence: degraded`，并在 gate report 中说明风险。

## 5. 脚本

**路径约定**：`scripts/`、`references/`、`assets/` 均相对本 skill 的 base directory 解析（`skill` 工具会报告该目录）。项目目录由 `--project` 指定，默认 `./paper`。

```bash
python scripts/scribe_init.py  --project ./paper --lang both --target tex
python scripts/scribe_check.py --project ./paper --strict
python scripts/scribe_check.py --project ./paper --allow-partial   # 轻量模式
python scripts/scribe_check.py --project ./paper --gate            # P6：校验工作流产物
```

若 `python` 不在 PATH，用绝对路径调用本机 Python 3.11+；脚本只用标准库，无需安装依赖。

- `scribe_init.py`：创建 `ledgers/`、`outline.md`、`plan.md`、`intake.md` 骨架。
- `scribe_check.py`：L1–L2 检查（**不含编译**），输出 `reports/check_<ts>.json` 与可读摘要。
- 退出码：`0` 通过；`1` 只有 minor；`2` 有 blocker 或（`--strict` 下）有 major。minor 不阻断 P5。
- 已实现规则（25 条）：`R-LEDGER-01/02/03`、`R-CITE-01/02/03/05`、`R-NUM-01/02/03`、`R-TERM-01`、`R-STRUCT-01/02/03/04`、`R-PROSE-01/02/03/04/05`、`R-BILING-01/02`、`R-HACK-02`、`R-GATE-01/02`。
- 已覆盖：账本结构与悬空引用、`.bib` key 缺失、`\ref`/`\label`、数字未登记（含 siunitx/全角/中文"百分之"）、数字单位与账本不一致、双语 P-ID 与逐段数字+单位、结构缺失、空泛句、超预算、P4 产物缺失或 findings 不合规。
- `--gate` 额外校验：`intake.md`/`plan.md`/`outline.md`/`findings.jsonl`/`decision_log.md` 是否存在，findings 是否 9 字段合法 JSON，independence 等级；缺一项即 blocker。
- **`--gate` 的边界**：它只验证"产物存在且格式合规"，**不能证明 critic 真的独立、findings 真的成立**。伪造一份合法 JSON 仍可绕过。对抗方式只有人工抽检（04 §2.3 的 canary、`inputs_read` 集合比对、换模型复检）。
- **未覆盖（必须人工或另跑命令）**：LaTeX 编译、Word 域更新、DOI 联网核验、未跟计量词的数字（如 `12 experiments`、`2×`）、论证质量。
- **参考层规则**（`R-CITE-04`、`R-TERM-02`、`R-*-1x` 等，见 03/05）脚本未实现，由 critic 按检查清单执行；不要因为它们没被脚本报出就认为已通过。
- 编译检查：`latexmk -pdf ...` 的退出码与 `.log` 是 L0 的唯一证据，脚本不代替；P6 gate 必须附编译日志或 waiver。
- 脚本只报事实与规则号，不做质量判断；质量判断归 critic 与人。

## 6. 反 hack 速查

| 症状 | 规则 | 处置 |
|---|---|---|
| 摘要以"随着…发展"开头 | R-PROSE-01 | 改写为靶子句 |
| 连续 3 句无具体信息 | R-PROSE-02 | 删或补数字/引用 |
| 并列 bullet ≥4 无递进 | R-PROSE-03 | 合并或改为论证 |
| novel/significant 无证据 | R-PROSE-04 | 删形容词或补对比 |
| 单节超预算 120% | R-PROSE-05 | 删减，不得扩写其它节 |
| 引用不支撑该句 | R-CITE-03 | 换引用或删断言 |
| 正文数字不在账本 | R-NUM-01 | 登记或改正文 |
| 术语变体混用 | R-TERM-01 | 统一为 glossary 首选 |

## 7. 失败处理

- **脚本 blocker**：不得继续写作；先修 L0/L1，再回到 P5。
- **critic 全绿**：触发 `R-HUMAN-01`，换一个 critic 或换模型重审；仍全绿则记录理由。
- **用户要求跳过 gate**：记 `waiver`，在最终报告里列出被跳过的检查与残余风险。
- **缺少数据/图表**：标 `unsupported`，不得编造数字。

## 8. 文件索引

| 文件 | 何时读 |
|---|---|
| `references/00-oracle-ladder.md` | 需要判定"这条能不能自动判"时 |
| `references/01-intake-and-plan.md` | P0/P1，提问清单与计划模板 |
| `references/02-ledgers.md` | P2/P3，账本字段与 P-ID 规范 |
| `references/03-drafting-rules.md` | P3，分章节写作法则 |
| `references/04-adversarial-review.md` | P4，critic 协议与 rubric |
| `references/05-consistency-bilingual-format.md` | P5/P6，一致性与双语/格式 |
| `references/06-final-gate.md` | P6，投稿前终检 |
| `assets/plan_template.md` | P1 |
| `assets/rubric.md` | P4 |
| `assets/submission_checklist.md` | P6 |
| `tests/fixtures/sample-paper/` | 自检：植入缺陷的回归样例 |
