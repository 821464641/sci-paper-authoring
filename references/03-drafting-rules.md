---
name: 03-drafting-rules
stage: P2→P3
scope: control / robotics / aerospace, EN+CN
requires: outline.md, claims.csv, numbers.csv, citations.csv, glossary.csv
---

# 03 · 起草法则（Drafting Rules）

> 只做一件事：把 P2 骨架写成 P3 正文——每节写什么、不写什么、怎么被查。`[machine-checkable]` = 可由 `scripts/scribe_check.py` 判定；`[human-judgment]` = 只能人判，脚本不得裁决。每节的"必须含/禁止"以本节"检查"行为准；"检查"行未覆盖的语义项一律按 `[human-judgment]` 处理。
>
> **标签口径**：`[machine-checkable]` 表示**可机检类别**，不表示脚本已实现该条。当前脚本实现的规则子集见 `SKILL.md` §5（约 19 条 R-*）；本节其余可机检项需扩展脚本或由 critic 用检查清单执行。把"可机检"误读为"已自动检查"是本 skill 最容易被滥用之处。

## 1. 适用场景与边界
| 项 | 规定 |
|---|---|
| 阶段 | P2 Skeleton → P3 Draft；不含 P4 对抗评审、P5 修订 |
| 学科 | 控制 / 机器人 / 航空航天：controller、estimator、planner、guidance、结构-控制耦合、仿真↔实验 |
| 读者假设 | 同领域专家，但不了解你的符号、平台与工况 → 每节自解释 |
| 产物 | 正文 EN（主稿）+ CN（评审/学位稿），P-ID 一一对应；.tex+.bib 与 .docx 同规则 |
| 前置 | `outline.md` 每节含 purpose / reader_question / target_claims / word_budget；四本账已建表 |
| 不做 | 期刊匹配、审稿模拟、bib 条目生成、DOI 真伪核查（属 P1/P5/P6） |

## 2. 段落级通用契约（所有节共用）
| 规则 | 判定 |
|---|---|
| 段首 `% [P-012]`（tex）/ `<!-- [P-012] -->`（md）/ docx 书签；一段一 ID，不跨节复用 | `[machine-checkable]`，缺/重号即 R-STRUCT |
| 每段首句 = 该段论点；禁止"随着…的发展/近年来…"开头 | `[machine-checkable]` 词表 R-PROSE-01 |
| 每个数字在 `numbers.csv` 存在，且其 `used_in` 含本 P-ID | `[machine-checkable]` R-NUM-01 |
| 每个 `\cite` 在 `citations.csv`、`verified=yes`，且 `used_in` 含本 P-ID | `[machine-checkable]` R-CITE-01 / R-CITE-02 |
| 每段的断言必须落在 `outline.md` 该节的 `target_claims` 覆盖范围内；无 claim 的过渡段显式标 `[transition]` | `[human-judgment]` |
| 术语首现登记 `glossary.first_use`；命中 `forbidden_variants` 即 R-TERM-01 | `[machine-checkable]` |
| 单段 ≤180 words；连续 ≥3 句无具体名词/数字/引用 → R-PROSE-02（**仅摘要/引言/讨论/结论**；方法/结果的技术性叙述不适用） | `[machine-checkable]` |
| 主张强度 ≤ `claim.status` 允许级（见 §5.1） | `[machine-checkable]` 交叉 `claims.csv` |

## 3. `ledgers/claims.csv` 绑定总表
| 节 | 允许 `claim_type` | `evidence_ids` 指向 | 最少条数 |
|---|---|---|---|
| Title | `novelty` | `cite_key`（缺口所依赖的先例 = `nearest_work`，1–3 个；缺则 R-CITE-04） | 1 |
| Abstract | `novelty` + `comparative` + `empirical` | `N12`；`F3` | 2（novelty + empirical） |
| Introduction | `novelty`（缺口）+ `comparative`（先例）+ `empirical`（失效幅度） | `cite_key;N12` | 3 |
| Related Work | `comparative` 为主，`novelty` 为辅 | `cite_key`，分号列表，每方法族 ≥2 | 每族 1 |
| Method | `mechanistic` | `eq.3;E1;F3` | 每假设/机制 1 |
| Results | `empirical` + `comparative` | `F3;T2;N12;E1` | 每子节 1 |
| Discussion | `limitation` + `mechanistic` | 只允许正文已出现的 ID | 每条局限 1 |
| Conclusion | `mechanistic` + `limitation` | 复用，禁止新增 ID | 1 |

`evidence_ids` 写法：分号分隔、无空格、只用账本内已有 ID；与 `02-ledgers.md` 一致：`N12`（numbers）、`F3`/`T2`（图/表）、`E1`（实验）、`cite_key` 原样。claim 文本必须能指认其 `evidence_ids` 中的实体，否则记 R-LEDGER 悬空。

## 4. 分章节法则

### 4.1 Title —— 目的：检索者 3 秒内判定"领域 + 做了什么 + 关键限定"
- 必须含：任务/对象 + 机制名 + ≥1 个限定（工况、约束、平台）；≥2 个 `glossary.term_en`。
- 禁止：novel / robust / efficient / enhanced / improved / Towards… / A Study of…；疑问句；未定义缩写；>1 个冒号 `[machine-checkable]`。
- 检查：8–18 words（中文 ≤25 字）；≥2 个 glossary 术语；命中禁用词即 R-PROSE-04 `[machine-checkable]`。
- claims：`novelty`×1，`evidence_ids` → 支撑"空白"的 `cite_key`；标题强度 ≤ 该 claim。
- 正例：EN "Load-Rate-Adaptive Impedance Control for Aerial Manipulators in Contact"；CN "接触作业下 aerial manipulator 的载荷变化率自适应阻抗控制"

### 4.2 Abstract —— 目的：四句内让审稿人决定是否继续读
- 必须含：靶子句 + 问题→方案 + 证据（≥2 个强数字，含相对量）+ 价值，四槽顺序固定。
- 禁止：引用；未在摘要内展开的缩写；"In this paper, we propose a novel method for…"（无机制名）`[machine-checkable]`；强度超过 `claim.status`。
- 检查：180–250 words（中文 300–400 字）；数字 ≥2 且 ≥1 个百分比；零 `\cite`；缩写本句或上句展开 `[machine-checkable]`。
- claims：`novelty` + `comparative`（基线必写）+ `empirical`（每个数字挂 `N12`）。

| 槽 | 内容 | 句数 | 通过判据 |
|---|---|---|---|
| T1 靶子句 | 具体场景 + 该场景下的具体失效条件 | 1 | 无 R-PROSE-01 词；含 ≥1 个具体系统/工况名词 `[machine-checkable]` |
| T2 问题→方案 | 既有做法的失效机制 → 本文机制（须命名） | 1–2 | 含因果标记（because / fail / over / under）；含 ≥1 个机制名词 `[machine-checkable]` |
| T3 证据 | 绝对量 + 相对量，带单位、基线与 n | 1–2 | 数字在 `numbers.csv` 且 `status=consistent`；≥1 个 % 相对量 `[machine-checkable]` |
| T4 价值 | 谁获得什么可测能力或边界 | 1 | 无数值；无 significance / importance / promising 类词 `[machine-checkable]` |

- 正例（T3 槽）：EN "Compared with fixed-gain impedance control, force RMSE drops from 3.1 mm to 1.4 mm over 200 trials (0.2–2 Hz), and settling time falls by 38%."；CN "与定增益阻抗控制相比，本文方法在 200 次试验（0.2–2 Hz）中将力 RMSE 由 3.1 mm 降至 1.4 mm，调节时间缩短 38%。"

### 4.3 Introduction —— 目的：4 段内让读者接受"缺口真实存在且本文正对缺口"
- 必须含：缺口链四步（下表）+ 两问锚 + 贡献列表；先例中最强一条必须给出失效条件。
- 禁止：前两段出现 "Smith et al. [3] proposed…"（报名字不报问题）`[machine-checkable]`；复述 Related Work `[human-judgment]`；报 Results 里没有的数字；贡献 >4 条。
- 检查：缺口链各步 ≥1 段 `[human-judgment]`；两问锚各 1 句且不合并 `[machine-checkable]`；贡献条目 3–4 `[machine-checkable]`。
- claims：`novelty`（缺口）+ `comparative`（先例失效）+ `empirical`（失效幅度），`evidence_ids` = `cite_key;N12`。

| 步 | 内容 | 落点 |
|---|---|---|
| 盘点 | 该问题已有几类方法族（给数字，如 3 类） | 第 1 段 |
| 先例 | 最强一条做到什么、在什么条件下失效 | 第 2 段 |
| 缺口 | 失效的机制性原因；说明为何调参/更大模型不解决 | 第 3 段 |
| 本文 | 一句话机制 + 它如何消除该原因 | 第 4 段首句 |

- 两问锚（放在贡献列表之前）：Q1"为何现在仍未解决"；Q2"没有本文，读者失去什么可测能力"。
- 贡献列表：`[动词] + [机制] + [证据 ID] + [边界]`；动词限于 propose / derive / identify / show / quantify；每条对应 ≥1 个 `claim_id`；禁用 comprehensive / extensive / systematic / first。
- "我们首次 / 据我们所知"须四条全满足，缺一改写为 "Prior X assume Y; none handles Z"：① `citations.csv` 的 `notes` 存检索库+检索式+日期；② 限定到具体子问题与条件；③ 同句给出最接近先例及区间；④ 不入 Title/Abstract。
- 正例：EN "Prior impedance controllers assume slowly varying payloads, yet at 0.5 Hz contact load changes their force error reaches 12–18%, which we attribute to the missing load-rate term."；CN "现有阻抗控制器假设载荷缓变，但在 0.5 Hz 接触载荷变化下力误差达 12–18%，本文将其归因于缺少载荷变化率项。"

### 4.4 Related Work（可并入 Introduction，缺口链不得因此省略）—— 目的：建立坐标系而非陈列文献
- 必须含：按方法族分组，每组 1 段，段末一句"与本文差异在 X"；≥1 个最接近工作给机制级差异。
- 禁止：逐篇 "Author et al. proposed…"；"Many works have studied…"（无数量无引用）；单句挂 >3 个引用 `[machine-checkable]`；写成 Method 预告 `[human-judgment]`。
- 检查：每段引用 ≤4 `[machine-checkable]`；每段含差异标记词（unlike / in contrast / differs）`[machine-checkable]`；每篇文献 `supports_claims` 非空 `[machine-checkable]` R-CITE-03。
- claims：`comparative` 为主、`novelty` 为辅；`evidence_ids` → `cite_key` 分号列表；本节不引入新数字。
- 正例：EN "Unlike learning-based policies that retrain per payload, the proposed controller adapts within one control cycle."；CN "与需按载荷重训的 learning-based 策略不同，本文控制器在一个控制周期内完成自适应。"

### 4.5 Method —— 目的：同行不看代码即可复现主要结果
- 必须含：可复现性三件套（假设表、参数表、符号表）+ 公式与文字分工 + 编号算法块。
- 禁止：隐藏关键超参；"obviously / clearly / it is easy to see" `[machine-checkable]` 词表；把实验设置写进 Method（入 Results 首段）`[human-judgment]`；公式无正文引用。
- 检查：假设编号连续 `[machine-checkable]`；参数表每个数值在 `numbers.csv` `[machine-checkable]` R-NUM-01；算法块有 Input/Output 行 `[machine-checkable]`；符号表覆盖全部记号 `[human-judgment]`。
- claims：`mechanistic` 为主，`evidence_ids` → `eq.3;E1;F3`。
- 三件套：假设表 A1..An 给"成立条件 + 违反后果 + 本文如何维持"；参数表给"符号 / 取值 / 单位 / 来源（数据文件或标定实验 ID）"；符号表给"记号 / 单位 / 首次出现节号"，同符号唯一，重复定义即 R-TERM。
- 公式与文字分工：公式写关系；文字写为何是该关系（物理/几何）、各项量纲与极限行为（→0、→∞）、哪些量可测。符号释义只在首现处；每式至少 1 次 `\eqref`；推导只留关键 3 步，余入附录。
- 算法块：Algorithm 编号；Input/Output 行；每行一个原子操作；循环不变式或终止条件；复杂度 O(·)；变量名与符号表一致；禁止未定义函数与 "do optimization" 式掩盖求解器。
- 正例：EN "Assumption A2 (rigid contact) holds within the 0.2–2 Hz band tested here; beyond 2 Hz the neglected compliance biases force estimates by up to 9%."；CN "假设 A2（刚性接触）在本文测试的 0.2–2 Hz 频段内成立；超过 2 Hz 时被忽略的柔度使力估计偏差达 9%。"

### 4.6 Results —— 目的：逐条兑现 Introduction 的 claim，并回答读者的下一个疑问
- 必须含：读者疑问链 + 图表先行 + 统计口径六项 + ≥1 段失败案例。
- 禁止：只报最好一次；混用 SD 与 CI 不标注；"significantly" 无检验；剔除试验不说明 `[human-judgment]`；"In this section, we present the experimental results."（零信息）`[machine-checkable]`。
- 检查：每个对比断言含数字 `[machine-checkable]`；数字在 `numbers.csv` 且 `consistent` `[machine-checkable]`；每图表被正文引用 ≥1 次 `[machine-checkable]` R-STRUCT；"significantly" 邻近窗口存在 p 或 CI `[machine-checkable]`。
- claims：`empirical` + `comparative`，`evidence_ids` → `F3;T2;N12;E1`。
- 疑问链：每小节首句回答上一节遗留疑问（"Having shown X, the open question is whether Y holds under Z."）；顺序固定为主结果 → 归因/消融 → 敏感性/边界 → 失败案例。
- 图表先行：先引用后出现；caption 自足（条件 + n + 误差定义 + 单位）；引用句必须写出图中事实，禁止裸引 "as shown in Fig. 3"。
- 统计口径六项：样本量 n（trials × seeds）；离散度定义（SD / IQR / 95% CI 及算法）；误差棒定义（如 ±1 SD over 5 seeds）；声称"优于"须给检验名 + 统计量 + p 或 CI 不重叠；实时性给平台、平均与最坏耗时、控制频率；失败样本剔除规则与数量显式写出。
- 正例：EN "Across 5 seeds and 40 trials, force RMSE falls from 3.1 to 1.4 mm (mean ± 1 SD, n = 200; paired t-test, p < 0.01)."；CN "在 5 个随机种子、40 次试验下，力 RMSE 由 3.1 mm 降至 1.4 mm（均值 ± 1 SD，n = 200；配对 t 检验，p < 0.01）。"

### 4.7 Discussion —— 目的：把结果升级为可迁移认识，同时划定可信边界
- 必须含：一句最重要发现（数字 + 归因）+ 能解释的现象 + 局限与对策配对。
- 禁止：引入新结果或新数字；只写 "future work will investigate" `[machine-checkable]`；重复 Results 的数字清单；"具有重要意义/提供了新思路"类断言 `[human-judgment]`。
- 检查：出现的数字必已在 Results 出现（`numbers.csv` 的 `used_in` 含 Results 段 P-ID）`[machine-checkable]`；每条局限含对策句 `[human-judgment]`；新增 claim 数 = 0 `[machine-checkable]`。
- claims：`limitation`×N + `mechanistic`；`evidence_ids` 只能引用正文已出现 ID。
- 模板：`[机制] explains [观测]，在 [条件] 下给出 [数字]`；句内必须有数字与归因，禁止 "performs better"。局限格式 `局限 → 影响范围 → 缓解（可执行）`；可解释但未验证的现象 ≤3 条，标 `speculative`、`status=unchecked`，不计入贡献。
- 正例：EN "The 38% settling-time gain is attributable to the load-rate term rather than to higher gains: removing it and retuning the gains cuts the gain to 6%."；CN "38% 的调节时间改善归因于载荷变化率项而非更高增益：去除该项并重新调参后，改善降至 6%。"

### 4.8 Conclusion —— 目的：给出可复用结论与明确下一步，不新增论证
- 必须含：3 句结构——机制结论 / 成立边界 / 下一步（具体到下一实验或工况）。
- 禁止：新数字、新引用、新 claim `[machine-checkable]`；复述摘要 `[human-judgment]`；致谢混入。
- 检查：≤120 words `[machine-checkable]`；新增 `\cite` 数 = 0 `[machine-checkable]`；新增 number 数 = 0 `[machine-checkable]`；含 under / within / for 限定词 `[machine-checkable]`。
- claims：`mechanistic` + `limitation`，复用正文已有 `evidence_ids`。
- 正例：EN "Within the 0.2–2 Hz contact band, the load-rate term alone keeps force error below 2 mm without retuning."；CN "在 0.2–2 Hz 接触频段内，仅凭载荷变化率项即可将力误差保持在 2 mm 以下而无需重调参。"

## 5. 中英语体差异

### 5.1 hedging 梯度（动词强度不得超过 `claim.status` 允许级）
| 级 | 动词（EN） | 证据门槛 | 允许的 `status` |
|---|---|---|---|
| 1 观察 | observe, report | 单次实验 + 有图 | `supported` / `partial` |
| 2 可能 | may, could | 相关性，无因果识别 | `partial` / `unsupported` |
| 3 提示 | suggest, indicate | ≥3 个条件同向 | `partial` |
| 4 支持 | support, is consistent with | 有对照 + 消融 | `supported` |
| 5 证明 | demonstrate, show | 对照 + 统计检验 + 机制 | `supported` |
| 6 确立 | establish, prove | 数学证明或公认基准 | `supported` + 定理 |

规则：`status=partial` 时禁用 demonstrate / show / establish `[machine-checkable]`；中文对应 观察到 / 可能 / 提示 / 支持 / 证明 / 确立，禁"充分证明"（无级，需降级或给定理）。

### 5.2 名词化与被动语态边界
- 允许被动：施事无关（trials were run；the gains were tuned）与步骤描述 `[human-judgment]`。
- 禁止：全段无施事而结论归属重要（"It is shown that…" → "We show that…"）`[machine-checkable]`（查段内主动句比例）；名词化 ≥3 连缀即改动词（the utilization of the optimization of the estimation → we optimize the estimator）`[machine-checkable]`；中文"通过…实现了…"英译优先主动 + 具体动词，不用 by means of `[human-judgment]`。

### 5.3 时态约定
| 内容 | 时态 | 示例 |
|---|---|---|
| 方法与实验操作 | 过去时 | We tuned the gains on the 3-DoF rig. |
| 图表呈现 | 现在时 | Fig. 4 shows the force response. |
| 公认事实/定理 | 现在时 | Newton's law states … |
| 本文机制与结论 | 现在时 | The rate term bounds the error. |
| 引言末交代本文做了什么 | 现在完成时 | We have derived a … |

### 5.4 中译英黑名单（命中即改写）
| 中文习惯 | 错误英译 | 改法 |
|---|---|---|
| 随着…的发展 | With the development of … | In [domain], X remains unsolved because Y |
| 具有重要的理论意义和实际价值 | has important theoretical and practical significance | 删，或改成具体可用能力 |
| 本文提出了一种新的方法 | This paper proposes a new method | We derive a controller that … |
| 取得了良好的效果 | achieves good results | reduces RMSE by 32% |
| 众所周知 | It is well known that … | 删，或给引用 |
| 进行了研究 / 对…进行了分析 | carried out research on / made an analysis of | study / derive / analyze |
| 在很大程度上 | to a great extent | 给百分比 |
| 有效地提高了 | effectively improved | 给数字与条件 |
| 基于…的基础上 | on the basis of … basis | based on |

### 5.5 双语对齐
- CN 与 EN 同 P-ID、同断言数；CN 不得扩写，不得补 EN 没有的结论 `[machine-checkable]` R-BILING；数字、单位、方向（升/降）、比较基线一致 `[machine-checkable]`。
- 中文标题不用书名号、不堆"研究/探索"，机制词与 EN 标题对应 `[human-judgment]`。

## 6. 反模式清单
| # | 症状 | 替换写法 | 判定 |
|---|---|---|---|
| 1 | 摘要以"随着…/近年来…"开头 | 具体失效条件 + 数字 | `[machine-checkable]` R-PROSE-01 |
| 2 | 连续 3 句无名词/数字/引用 | 补一条量化事实，或整段删除 | `[machine-checkable]` R-PROSE-02 |
| 3 | 用"显著"但无检验 | 给 p 或 CI，或降级为 observed | `[machine-checkable]` |
| 4 | 贡献列表 5 条以上并列 | 合并到 3–4 条，每条带 `evidence_ids` | `[machine-checkable]` R-PROSE-03 |
| 5 | Related Work 逐篇罗列 | 按方法族分组，段末给差异句 | `[human-judgment]` |
| 6 | 结果只报最好种子 | 报 mean ± SD over n seeds | `[machine-checkable]` |
| 7 | Discussion 冒出新的数字 | 删除，或退回 Results | `[machine-checkable]` |
| 8 | Conclusion 复述摘要 | 机制结论 + 边界 + 下一步 | `[human-judgment]` |
| 9 | 全段被动无可归属主语 | 至少一句主动点明谁做了什么 | `[human-judgment]` |
| 10 | 图/表正文从未引用 | 补引用句，或删图表 | `[machine-checkable]` R-STRUCT |
| 11 | CN 版比 EN 版多出断言 | 同 P-ID 同断言数，删多余结论 | `[machine-checkable]` R-BILING |

## 7. P3 出闸自查（缺项不得进 P4）
- [ ] 每段有唯一 P-ID 且与 `outline.md` 节预算对齐；`claims.csv` 每个 claim 至少被正文引用 1 次 `[machine-checkable]`
- [ ] 正文全部数字在 `numbers.csv` 且 `status=consistent`；全部引用 `verified=yes` 且绑定 ≥1 claim `[machine-checkable]`
- [ ] 摘要四槽齐全、无引用、无未展开缩写 `[machine-checkable]`
- [ ] 每节首句回答 `outline.md` 的 `reader_question` `[human-judgment]`
- [ ] hedging 动词级 ≤ `claim.status` 允许级 `[machine-checkable]`
- [ ] Discussion 与 Conclusion 新增数字数 = 0 `[machine-checkable]`
- [ ] EN/CN 段落 ID 与断言数对齐 `[machine-checkable]`
