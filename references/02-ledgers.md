# 02 · 五个账本与 P-ID 约定

账本的作用是**把内隐状态外化**，让长程写作不依赖模型的记忆。每阶段从账本重建上下文，而不是从聊天记录里回忆。

## 账本总览

| 账本 | 管什么 | 谁更新 | 检查规则 |
|---|---|---|---|
| `ledgers/claims.csv` | 每个断言及其证据 | drafter，P2 建种子、P3 增补 | R-LEDGER-01、R-STRUCT-02 |
| `ledgers/citations.csv` | 每个引用及其支撑关系 | drafter，P3 | R-CITE-01..03 |
| `ledgers/numbers.csv` | 每个数字的单一来源 | drafter，P3 | R-NUM-01..03 |
| `ledgers/glossary.csv` | 术语与中英映射 | drafter，P2 建、P3 增补 | R-TERM-01..02 |
| `outline.md` | 章节目的、读者问题、预算 | planner，P2 | R-STRUCT-01、R-PROSE-05 |

**单一来源原则**：同一个数字只允许在 `numbers.csv` 定义一次，正文全部引用它；发现正文出现账本里没有的数字，一律 blocker（不是 warning）。

## P-ID：段落锚点

每一段必须有唯一 ID，形式 `P-<三位数>`，按全文顺序。三种格式的写法：

```latex
% [P-012]
This section reports the tracking error under wind disturbance.
```

```markdown
<!-- [P-012] -->
This section reports the tracking error under wind disturbance.
```

```
Word：在段首插入书签 P012，或用隐藏文字 [P-012]（交付前清除）
```

解析正则：`\[P-(\d{3})\]`。

**用途**：
- findings 定位（`locus: P-012`）；
- 双语对齐（EN 与 CN 使用同一组 P-ID）；
- 账本 `used_in` 字段；
- 修订追踪（哪段被改过）。

## claims.csv

```csv
claim_id,section,claim_text,claim_type,evidence_ids,status,risk,notes
C1,Abstract,"闭环评估使最差个体的跟踪误差降低 42%",empirical,N12;F3;T2,supported,high,
C2,Introduction,"开环最优设计在摄动下系统性失效",mechanistic,N07;N08;C12,partial,high,"仅 2 个平台验证"
C3,Discussion,"该失效源于控制权限与几何耦合",mechanistic,C14,unsupported,high,"需补充消融"
```

- `claim_type`：`empirical`（实验事实）/ `mechanistic`（机制解释）/ `novelty`（新颖性主张）/ `comparative`（对比主张）/ `limitation`（局限）。
- `status`：`supported`（有直接证据）/ `partial`（间接或单场景）/ `unsupported`（无论据）/ `unchecked`。
- `risk`：`high` 的 claim 若无证据，直接 blocker。
- **novelty 类 claim 必须绑定 `nearest_work` 对比**，否则 R-CITE-04。

## citations.csv

```csv
cite_key,doi,title,year,venue,used_in,supports_claims,verified,notes
smith2024,10.1109/TRO.2024.1234567,"Robust Aerial Manipulation via Closed-Loop Design",2024,IEEE T-RO,P-004;P-018,C2,yes,
lee2023,,  "Learning-Based Control for UAV Manipulators",2023,ICRA,P-005,C2,no,"无 DOI，需补 arXiv 或出版社链接"
```

- `verified=yes` 必须同时有 `doi` 或可核查 URL；`no` 的引用不得进入终稿。
- `used_in` 与 `supports_claims` 不能为空；空 = 装饰性引用，触发 R-CITE-03。
- **引用必须支撑其所在句的具体断言**。句中说"显著提升鲁棒性"，引用却是综述，属不支撑。

## numbers.csv

```csv
number_id,value,unit,definition_source,used_in,status,notes
N12,42,%,"results/exp3.csv 第 2 列，相对 baseline 的 RMSE 降幅",P-007;P-021;T2,consistent,"n=50, 95% CI [38,46]"
N13,0.87,m,"results/exp3.csv 第 5 列，末端位置 RMSE",P-009,consistent,
```

- `value` 存**规范化后的值**（不要存 "约 42%"）；单位单独一列。
- `definition_source` 必须能指回具体文件/表/脚本，不能写"实验数据"。
- 正文出现 `42%` 而账本无 N12 → R-NUM-01。
- 同一数字多处出现，全部用同一个 number_id。
- **脚本覆盖边界**：`scribe_check.py` 识别带单位、百分号、`\SI{}{}`/`\qty{}{}` 的定量断言，以及带计数计量词的数字（`50 trials`、`3 baselines`、`2 times`、`50 条`）。**未跟计量词的整数**（如 `12 experiments`）不会被自动判为未登记，须在 P5 人工抽查并在 gate report 记录抽查比例。这是有意的取舍——全量整数检查会把节号、图号、年份误报成 blocker。

## glossary.csv

```csv
term_en,term_cn,definition,first_use,forbidden_variants,notes
aerial manipulator,空中机械臂,"搭载机械臂的多旋翼平台",P-001,"flying arm;UAV manipulator;aerial robot arm","全文首选"
tracking error,跟踪误差,"期望轨迹与实际轨迹之差",P-006,"following error;trajectory deviation",
```

- `forbidden_variants` 命中即 R-TERM-01（区分大小写、按词边界匹配）。
- 缩写：`first_use` 段落必须出现全称 + 缩写，否则 R-TERM-02。

## 更新顺序（重要）

每完成一段，按固定顺序更新，避免交叉污染：

```
1. claims.csv   （新增/修改断言）
2. numbers.csv  （断言引用的数字）
3. citations.csv（断言引用的文献）
4. glossary.csv （新术语）
5. outline.md   （该节 status: drafted）
```

冲突裁决优先级：**数据文件 > numbers.csv > 正文**。正文与账本不一致时，先改正文，不得反过来改账本迁就正文（除非数据文件本身更新，需记录 `decision_log`）。

## 脚本已实现的规则（与 `scribe_check.py` 一一对应）

| 规则 | 含义 | 级别 |
|---|---|---|
| R-LEDGER-01 | 账本缺失、缺列、空表、重复 ID | blocker |
| R-LEDGER-02 | 账本交叉引用悬空或位置不符（`used_in`/`first_use`/`supports_claims`/`evidence_ids` 指向不存在，或该段确实不含该数字/引用） | major |
| R-LEDGER-03 | `evidence_ids` 形态无法识别 | minor |
| R-CITE-01 | 正文引用未登记 | blocker |
| R-CITE-02 | 引用未核实或从未被使用 | minor |
| R-CITE-03 | 引用未绑定 claim，或 `verified=yes` 无 DOI | major |
| R-CITE-05 | `.bib` 中不存在该 cite key | blocker |
| R-NUM-01 | 正文数字未登记 | blocker |
| R-NUM-02 | claim 文本数字未登记，或正文数字单位与账本不符 | major |
| R-NUM-03 | `used_in` 指向不存在的段落 | minor |
| R-TERM-01 | 使用了 glossary 的禁用术语变体 | major |
| R-STRUCT-01 | 章节与 outline 不匹配、缺 reader_question | blocker |
| R-STRUCT-02 | claim 无证据，或高风险 claim 为 unsupported | blocker |
| R-STRUCT-03 | 全文无 P-ID 锚点 | major |
| R-STRUCT-04 | `\ref`/`\label` 不配对、图表未被引用 | major |
| R-PROSE-01 | 摘要空泛开头 | major |
| R-PROSE-02 | 连续 3 句无具体信息（仅摘要/引言/讨论/结论） | minor |
| R-PROSE-03 | 4 条以上并列列表无递进 | minor |
| R-PROSE-04 | 无证据的形容词断言 | major |
| R-PROSE-05 | 单节超预算 120% | major |
| R-BILING-01 | 中英 P-ID 不对齐 | blocker |
| R-BILING-02 | 同一 P-ID 的中英数字不一致 | blocker |
| R-HACK-02 | 跨节近似重复句 | major |
| R-GATE-01 | P4/P6 产物缺失、findings 不合规、independence=none | blocker |
| R-GATE-02 | independence 未记录或为 degraded 但无 waiver | major |

其余 `R-*-1x` 规则见 05，属人工/扩展脚本执行层。

## findings 记录（critic 与脚本共用）

脚本输出的 findings 在 `reports/check_*.json` 中；critic 输出到 `findings.jsonl`。两者共用同一 schema，**9 个字段，缺一无效**：

```json
{"finding_id":"F-001","rule":"R-CITE-02","dimension":"A2","severity":"blocker","locus":"P-012","evidence":"原文≤15词 + 为何是问题","fix":"可执行动作","disproof":"什么证据成立则本条不成立","source":"critic"}
```

- `rule` 必须来自本文档或 `00`/`03`/`05` 定义的规则族；`dimension` 必须是 A1–A9。
- 脚本类 finding 的 `dimension` 可填 `null`、`disproof` 可填 `"n/a"`，但字段必须存在。
- `locus` 必须是真实存在的 P-ID 或 `文件:行`；幻觉 locus 使该条作废。

## 常见错误

| 错误 | 后果 | 正确做法 |
|---|---|---|
| 先写完再补账本 | 事后补账必然漏、且会迁就正文 | 边写边登记 |
| 一个数字多处手打 | 改一处漏一处 | 用 number_id 引用 |
| 引用只写 cite_key | 无法核实、无法判断支撑关系 | 必填 doi/title/year 与 supports_claims |
| 术语表只写英文 | 中文版漂移 | 中英成对维护 |
| P-ID 重排 | findings 定位失效 | 只增不改；删除段落保留空号 |
| glossary 里放同义词 | 检查形同虚设 | 同义词进 forbidden_variants |

## 最小可运行示例

见 `tests/fixtures/sample-paper/ledgers/`：五个账本各含 2–5 行，配套正文含 7 类植入缺陷，可直接用于回归测试。
