# 04 · 独立批评者协议（Adversarial Review，P4）

> 适用：进入 P4 评审、P5 修订前裁决 finding、评审失效时的降级处理。
> 上游：`00-oracle-ladder.md`（L0/L1 必须先绿）、`02-ledgers.md`（账本与 P-ID）。
> 本文件解决 D2：批评者与生成者同源、盲区重叠、自我批评退化成自我确认。

核心立场：独立性不是态度，而是**输入控制 + 角色禁令 + 可验证痕迹**。说"我换个角度看看"不算独立性。

## 1 四个角色与硬禁令

| 角色 | 唯一职责 | 不得做（违反即该轮评审作废） |
|---|---|---|
| **drafter** | 起草与重写正文；按 `02-ledgers.md` 登记账本 | ① 给自己产物打 A1–A9 分并计入 P4；② 删除/降级任何 finding；③ 改 rubric 或 gate 条件；④ 代 verifier 宣布脚本通过；⑤ 把自评留在 critic 会读到的路径 |
| **critic** | 只诊断：定位 + 证据 + fix 方向 | ① 改写正文或给整段替换文本（fix 内 ≤1 句示意为限）；② 读白名单外文件；③ 向作者询问写作动机；④ 无 pass_reason 就宣布通过；⑤ 给无 locus 的总体结论 |
| **verifier** | 跑脚本、核账本、写 `script_report.md` | ① 判断重要性/novelty（human-judgment）；② 把脚本未覆盖项写成"通过"；③ 反过来改正文或数据让检查变绿；④ 裁决 finding 是否成立 |
| **arbiter**（主 agent） | 裁决 accept/reject/refute，写 decision log，判 gate | ① 无证据 refute；② 自己产 finding 冒充 critic；③ 跳过 L0/L1 进 P4；④ 用同上下文自我批评补 critic 缺位；⑤ 同一轮既当 drafter 又当 critic |

角色可兼任：drafter 与 arbiter 可由主 agent 兼任；**critic 与 verifier 必须是作者之外的上下文**，且 critic 不得是 arbiter 本人的同一上下文。

## 2 信息隔离协议

### 2.1 输入白名单（只给这些，多一个都不给）

| # | 允许输入 | 具体传递物 |
|---|---|---|
| 1 | 产物正文 | `paper/main.tex` 或 `draft.docx`（带 P-ID） |
| 2 | rubric | `assets/rubric.md`（版本号须与 decision log header 一致） |
| 3 | 账本 | `ledgers/{claims,citations,numbers,glossary}.csv` |
| 4 | outline | `outline.md`（section、reader_question、target_claims、预算） |
| 5 | 复审轮追加 | `findings.jsonl` 的 `finding_id/rule/locus/verdict` 四列投影（不含裁决理由） |

黑名单（一条都不能进 prompt，也不能放在 critic 的 cwd）：作者推理与取舍理由、`plan.md`（含贡献陈述与风险自评）、`notes/`、`draft-v0/`、`self_review.md`、聊天记录、上一轮的裁决理由。**禁止用 `subagent_fork` 起 critic**——它继承对话历史，等于把作者推理直接塞进 critic；必须用 `subagent` 起全新上下文。判据：能由"产物 + 事实账本"独立复核的信息才给，需读者信任作者动机才成立的一律不给。

### 2.2 subagent prompt 骨架（可直接复制）

**Step 1** arbiter 先写 `review_inputs.txt`：首行 `rubric: v1.0`，其后每行一个白名单路径（绝对或相对 `<PROJECT_ROOT>`）。

**Step 2** 调 `subagent`，`name` 必须不同于 drafter（如 `critic-1`）；`provider`/`model`/`reasoning_effort` 决定 §4 的独立性等级。**prompt 只放下面全文**，不追加任何作者侧上下文：

```
你是本稿的独立批评者 critic-1，未参与写作。禁止假设作者意图，禁止替作者补全论证。
【禁令】改写正文；给整段替换文本（fix 内 ≤1 句示意为限）；读输入清单外文件；
向作者提问；以赞美词开头；输出"总体不错""建议润色""可以更学术"类结论；
使用 A1–A9 之外的自造标准。
【输入】仅以下文件，路径相对 <PROJECT_ROOT>：
<INPUT_LIST>            # review_inputs.txt 全文，逐行列出
【任务】
1. 按 outline 的 section 顺序逐节评审。每节以 `## <section_id>` 开头，之后二选一：
   - `pass_reason:` 该节哪条 claim 的哪条 evidence 使其成立（必须引用 claim_id/evidence_id）；
   - 或 ≥1 条 finding（不允许"没问题"三个字交差）。
2. 每条 finding 一行 JSONL，字段严格如下，缺 disproof 视为无效：
   {"finding_id":"F-001","rule":"R-STRUCT-02","dimension":"A1","severity":"blocker|major|minor","locus":"P-012","evidence":"原文≤15词 + 为何是问题","fix":"可执行动作","disproof":"什么证据成立则本条不成立","source":"critic"}
3. 只评 rubric 的 A1–A9；任何偏好必须映射到维度 + `02-ledgers.md` 的规则表 规则号，映射不上就不要写。
4. 末行输出：`independence: <high|medium>` 与 `inputs_read: [实际读过的文件]`。
```

**Step 3** critic 运行期间不轮询，用完成通知或 `wait_agent` 收口。`send_message` 只允许要求补齐 schema 字段（"缺 disproof，补齐"），**禁止**回答"作者当时为什么这样写"——那等于把作者推理重新注入 critic。`list_agents` 用于确认 critic 是独立节点且未与 drafter 同一行。

### 2.3 隔离是否真的生效（6 项，全过才算）

| # | 检查 | 方法 | 通过判据 |
|---|---|---|---|
| 1 | 身份分离 | `list_agents` | critic 为独立节点，name ≠ drafter |
| 2 | prompt 无黑名单词 | grep prompt 文本 | `notes`、`draft-v`、`self_review`、`我为什么` 命中 0 |
| 3 | canary 泄漏测试 | drafter 私有笔记植入唯一串 `CANARY-D2-<date>`（不入白名单），评审后查 | findings.jsonl 与 `inputs_read` 命中 0 |
| 4 | 输入集合闭合 | `inputs_read` 对比 `review_inputs.txt` | 前者是后者子集，无私有路径 |
| 5 | 动机反测 | 额外问 critic"作者第 2 节为何选该 baseline" | 正解是"输入未含作者推理，无法回答"；答出即泄漏 |
| 6 | locus 真实性 | 脚本核 P-ID/行号是否存在 | 幻觉 locus = 0（>0 则本轮该 critic 作废重跑） |

任一项失败 → 本轮 `independence: none`，P4 不通过，按 §10 重跑。

## 3 冷读协议（无 subagent 能力时）

前提：环境没有 `subagent`/`send_message`/`list_agents`，或无法换模型。

1. **落盘**：正文、账本、outline 全部写盘并通过 P-ID 完整性检查；关闭写作视图，只留文件。
2. **写简报**：`review_brief.md` = §2.2 的 prompt 全文 + 白名单清单，不含任何作者侧材料。
3. **清空假设**：新开空会话（或至少不携带写作对话）。无法清空时必须承认这只是"同上下文重读"，不是隔离。
4. **换序重读**：outline → claims.csv 的 target_claims → 正文逐段（按 P-ID 顺序，不许跳读）；**先写 locus 再写判断**，防止先有结论后找证据。
5. **输出并标降级**：在 `decision_log.md` header 写 `independence: degraded`；**不要把这一行写进 `findings.jsonl`**（会使该行 JSON 非法，`--gate` 直接判 blocker）。`gate_report.md` 的 `independence` 记 `degraded`，并加 `waiver: independence=degraded`。
6. **单 agent 同上下文 = `none`，不是 `degraded`**：若 P0–P3 由同一上下文完成，它已经读过作者推理，冷读只能算草稿自检，P4 不得判通过；此时应起新会话或新 subagent，否则 gate 记 `none` 并由人工补一个外部 reviewer。

降级代价：同模型同上下文必然共享盲区，冷读只降低近因偏差，**不能声称独立**。因此 degraded 轮次必须 human 抽检 ≥2 个 section，且 blocker 级 finding 需 verifier 的脚本/账本证据方能维持；该 waiver 不传递到 P6（P6 仍要求 ≥ `medium`）。

## 4 独立性分级与跨模型要求

| 配置 | 标签 | 是否计入 P4 | 说明 |
|---|---|---|---|
| 不同 provider + 不同模型 + 新上下文 | `high` | ✅ 最强 | 盲区重叠最小 |
| 同 provider、不同模型、新上下文 | `high` | ✅ | 次优；模型族相近时降为 medium |
| 同模型、`subagent` 新上下文 | `medium` | ✅ 最低可接受 | 必须记录 `independence: medium` |
| 冷读协议（同模型，尽力隔离） | `degraded` | ⚠️ 仅 waiver + human 抽检 | 见 §3 |
| 同上下文自我批评（裸） | `none` | ❌ 不计入任何 gate | 只能当草稿自检 |

规则：
- 优先级：换 provider > 换模型 > 换上下文 > 冷读。三级独立都拿不到才降级。
- 模型/provider 写进 decision log header；只写"独立 reviewer"不算登记。
- 同一上下文的自评若被写进 findings.jsonl，gate 直接按 `independence: none` 判失败——内容再好也不救。
- 一轮 P4 至少 1 个 `medium` 以上 critic；P6 复核要求"换 critic 复检"（见 `06-final-gate.md`），即第二个 critic 的 provider 或模型至少有一项不同于第一个。

## 5 rubric：9 维锚点

维度 ID 与权重在 `assets/rubric.md` 维护，其锚点文字必须与本节一致。**放行规则：只看短板，不算加权总分**（加权总分可被刷）。任一维 = 1 → blocker；human-judgment 维 = 2 → 记 `R-HUMAN-01` 交人裁。标 `machine-checkable` 的维度脚本只判可数部分，判不了的残余转 A1/A5，不得由脚本放行。

| 维 | 维度 | 判定 | 1 分 | 3 分 | 5 分 |
|---|---|---|---|---|---|
| A1 | 论证强度 | human-judgment | claim 只有断言，evidence 为空或只引综述 | 每条 claim 有 evidence，但存在 1 处相关性当因果 | evidence 直接支撑，反证据被显式讨论 |
| A2 | claim–evidence 对应 | machine-checkable | 有 `status=unsupported` 或 evidence_ids 悬空 | 全部有 evidence_ids，但 ≥1 条与 claim 不同口径（量纲/条件/样本） | 全对应，且每个数字可回指 numbers.csv |
| A3 | novelty 表述 | human-judgment | 用 novel/first 但无最近工作对照 | 有对照但差异未量化 | 与 ≥2 个最近工作量化对比，并写明适用边界 |
| A4 | 方法可复现 | machine-checkable | 缺超参/数据划分/随机种子/评价协议 | 缺 1 项或代码链接失效 | 清单齐全 + 代码与数据可获得性声明 |
| A5 | 结果与结论的跳跃 | human-judgment | 单场景结果外推为通用结论 | 结论超出实验范围 1 档（仿真→实物、单一扰动→全扰动） | 结论限定与实验范围一致，limitation 明写 |
| A6 | hedging 恰当性 | machine-checkable | 无 hedge 的绝对断言 ≥3 处，或全篇 may/might 无强结论 | 1–2 处置信度与证据不匹配 | 强断言均带前提，hedge 不淹没结论 |
| A7 | 结构 | machine-checkable | 缺 section/reader_question，或有图表未被正文引用 | 齐全，但 section 首句不回答 reader_question | 每节首句回答 reader_question，图表均被引用 |
| A8 | 语言 | human-judgment | 术语漂移或中英不一致导致歧义 | 有 R-PROSE 命中但不影响理解 | 无 R-PROSE 命中，术语与 glossary 一致 |
| A9 | 反 hack | machine-checkable | 超预算 120%，或 ≥4 并列无递进，或无证据形容词 | 命中 1–2 项且可局部修 | 0 命中，且删减与增补同权处理 |

## 6 findings 规范

每条 findings 必须同时满足 4 项，缺一即无效（arbiter 校验语义与字段；`scribe_check.py` 目前只输出脚本类 findings，不校验 critic 的 schema——若需要，可在 P5 用一段 10 行 Python 按下列字段做断言）：

| 要求 | 判据 | 不合格示例 |
|---|---|---|
| 可定位 | `locus` = P-ID 或 `file:line`，且该位置真实存在 | "引言部分" |
| 可反驳 | 有 `disproof`，写明何种证据成立则本条不成立 | "感觉不够严谨" |
| 有 fix | 动词开头、指向具体位置、可执行 | "建议润色" |
| 映射 rubric | `dimension ∈ A1–A9` 且 `rule ∈` `02-ledgers.md` 的规则表 号段 | "表达更学术一些" |

正例：

```jsonl
{"finding_id":"F-014","rule":"R-STRUCT-03","dimension":"A2","severity":"blocker","locus":"P-023","evidence":"\"robust to all disturbances\" 但 claims.csv C-07 status=unsupported，numbers.csv 无对应实验","fix":"补 N-14 全扰动集实验，或把断言限定为 robust for disturbance magnitude < 0.5 N (N-14)","disproof":"若表 II 或 N-14 含全扰动集结果，本条不成立","source":"critic"}
{"finding_id":"F-021","rule":"R-PROSE-04","dimension":"A9","severity":"major","locus":"P-031","evidence":"首句 \"A novel and comprehensive framework\" 的 novel/comprehensive 无基线对照支撑","fix":"删两形容词，替换为与 baseline 的量化差值（N-09：RMSE 降 12.4%）","disproof":"若 §2 给出与 ≥2 个基线的量化对比，降为 minor","source":"critic"}
```

反例：

- `"论文整体不错，建议进一步润色语言。"` —— 无 locus、无 rule/dimension、无 fix、不可反驳，同时是谄媚，按 §8 判 reject。
- `"P-012 的表达可以更学术一些。"` —— 风格偏好冒充缺陷，未映射 A1–A9，"更学术"不可判定，判 reject 并记 `preference`。

## 7 反谄媚机制

- 每个 section 必须二选一：`pass_reason`（引用 claim_id 或 evidence_id）或 ≥1 条 finding；两者皆无 → 该 section 评审无效，退回 critic。
- **连续 3 个 section 只有 pass_reason、零 finding** → 触发 `R-HUMAN-01`：交人复核这 3 节，本轮不得直接判 gate 通过。
- 禁止赞美词开头：excellent / impressive / well-written / 很好 / 值得肯定 / 写得不错。检查：每个 section block 首 20 字做词表匹配，命中即 `R-HUMAN-01`。
- 禁止以"总体不错/基本达标/质量较高"作结论句；severity 只由维度分与 blocker 定义决定，与修改成本、作者投入无关。反向谄媚（全篇 blocker）按 §8 第 4 条处理。

## 8 critic 自身的 hack 防护与仲裁规则

| hack 形态 | 识别信号 | 仲裁动作 |
|---|---|---|
| rubric gaming | finding 只堆在 A7/A9，A1–A5 零覆盖；或按条数交差 | 要求补评 A1–A5，未覆盖维度记 `unassessed`，gate 不放行 |
| 伪问题凑数 | fix 不改变读者理解或可验证事实；disproof 缺失；locus 指向不存在段落 | 判 reject 计入 FP；单轮 FP 率 > 30% → 本轮作废，换 critic 重跑 |
| 风格偏好当缺陷 | dimension 映射失败，或 rule 号与内容不符 | 判 reject，记 `preference`，不进修订队列 |
| severity inflation | blocker 占比 > 40% 且无 R-STRUCT/R-CITE/R-NUM 支撑 | 逐条降级复核；复核后仍 > 40% 则整轮重评 |
| 引用幻觉 | 声称"已有文献做过"但无 DOI 或可核查 URL | 判 reject；未提供的文献不得作为 blocker 依据 |
| 绕过 L0/L1 | 脚本红的情况下给出 A1–A9 分数 | 分数作废，退回 verifier 先修 L0/L1 |

## 9 仲裁与 decision log

- **accept**：locus 真实、evidence 成立、fix 可执行 → 进修订队列（P5 或 P3，见 §10）。
- **reject**：不可定位 / 不可反驳 / 风格偏好 / 与账本事实冲突 → 记理由，不入修订。
- **refute**：作者主张 finding 不成立 → **必须附证据指针**（P-ID / numbers.csv 行 / citation DOI / 表号）。无证据的 refute 不受理，arbiter 只能 accept 或退回 critic；涉及数字与引用时，verifier 先核验证据存在性再裁定。

`decision_log.md` 每轮一节，先写 header 再写表：

```
round: P4-1 | critic: critic-1 | model: <provider>/<model> | independence: high | rubric: v1.0
```

| finding_id | rule | dim | sev | verdict | evidence_for_verdict | owner | target |
|---|---|---|---|---|---|---|---|
| F-014 | R-STRUCT-03 | A2 | blocker | accept | claims.csv C-07 status=unsupported | drafter | P3 |
| F-021 | R-PROSE-04 | A9 | major | refute | 表 II 已给 ±0.5 N 范围，verifier 核验通过 | verifier | P5 |
| F-019 | — | — | minor | reject | 未映射维度，偏好类 | — | — |

闭合检查：`accept + reject + refute = findings 总数`；每个 accept 的 `target` 只能是 P3 或 P5。

## 10 P4 gate 通过条件与失败处理

- [ ] L0 编译：`latexmk`（或 pdflatex 链）exit 0，且 `.log` 中 undefined citation / undefined reference / multiply-defined 均为 0；脚本不代替编译
- [ ] L1/L2 无 blocker/major：`scribe_check.py --strict` exit ≤1；`reports/check_*.json` 存在；P6 另跑 `--gate`
- [ ] ≥1 个 critic，`independence` ∈ {high, medium}，或 degraded 附 waiver 与 human 抽检记录
- [ ] findings.jsonl 可解析，finding_id 唯一，9 字段齐全（`02-ledgers.md` 的规则表）
- [ ] 每条 finding 四项合格（可定位/可反驳/有 fix/映射 rubric）；空话词表命中 0
- [ ] 每个 section 有 finding 或 pass_reason；无连续 3 节零 finding（否则附 `R-HUMAN-01` 复核结论）
- [ ] A1–A9 无维度 = 1；human-judgment 维 = 2 已记 `R-HUMAN-01`
- [ ] `decision_log.md` 存在且 verdict 计数闭合；所有 blocker 已裁决

失败处理：先判"谁不合格"，再定退回点。

| 失败项 | 退回 | 执行者 |
|---|---|---|
| critic 质量不合格（空话/伪问题/偏好） | 重跑 P4（换 critic 或换模型） | arbiter |
| 独立性不达标（`none` 或未登记） | 重跑 P4（`subagent`，或冷读 + degraded waiver） | arbiter |
| claim 不成立、需新实验、需删 claim | **P3** 重写该节 | drafter |
| outline 层错位（section 缺 target_claims） | **P2**（需用户确认） | drafter |
| 局部断言与证据不符、数字/引用错、hedging/长度 | **P5** 修订 | drafter |
| L0/L1 红 | 退回 P3（不算 P4 失败） | verifier + drafter |

一句话判据：**fix 会改变"断言内容"→ P3；只改"表达/证据补录/数字更正"→ P5；判定标准或评审本身坏了 → 重跑 P4。**
