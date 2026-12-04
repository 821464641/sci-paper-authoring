# Rubric — 独立批评者评分表（A1–A9）

critic 只诊断、不改写。每个维度按 1/3/5 打分，并给出**至少一条可定位证据**（P-ID）。无证据的分数无效。

**放行规则：只看短板，不算加权总分。** 加权分是 rubric gaming 最直接的利用通道；任一维 = 1 → blocker；human-judgment 维 = 2 → 记 `R-HUMAN-01` 交人裁。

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

## 维度 → 可引用的规则号（finding 的 rule 字段只能取这些）

| 维度 | 可用规则号 |
|---|---|
| A1 论证强度 | `R-STRUCT-02`；无法机检时用 `R-HUMAN-01` |
| A2 claim–evidence | `R-LEDGER-02`、`R-LEDGER-03`、`R-CITE-03`、`R-NUM-01`、`R-NUM-02` |
| A3 novelty 表述 | `R-CITE-04`（参考层，脚本未实现）、`R-PROSE-04` |
| A4 方法可复现 | `R-HUMAN-01` |
| A5 结果→结论 | `R-STRUCT-02`、`R-HUMAN-01` |
| A6 hedging | `R-PROSE-04`、`R-HUMAN-01` |
| A7 结构 | `R-STRUCT-01`、`R-STRUCT-04` |
| A8 语言 | `R-TERM-01`、`R-PROSE-01`、`R-PROSE-02`、`R-BILING-01`、`R-BILING-02` |
| A9 反 hack | `R-PROSE-03`、`R-PROSE-05`、`R-HACK-02`、`R-BILING-02` |

`R-HUMAN-01` 不是脚本规则，是"该维度必须人裁"的标记；它不需要 `scribe_check.py` 实现。

## 评分表

| 维度 | 分数(1/3/5) | 证据(P-ID) | 主要问题 | 建议 fix |
|---|---|---|---|---|
| A1 论证强度 | | | | |
| A2 claim–evidence | | | | |
| A3 novelty 表述 | | | | |
| A4 方法可复现 | | | | |
| A5 结果→结论 | | | | |
| A6 hedging | | | | |
| A7 结构 | | | | |
| A8 语言 | | | | |
| A9 反 hack | | | | |

## 强制规则

1. 每个维度必须给证据；给不出就写 `insufficient evidence`，不得猜。
2. 禁止以赞美句开头；禁止"总体不错/建议润色"类结论。
3. 每个 section 至少一条 finding，或写明"通过的理由"（≥2 句，具体，引用 claim_id / evidence_id）。
4. 连续 3 个 section 零 finding → 触发 `R-HUMAN-01`，由 arbiter 换 critic 复检。
5. 分数不得因篇幅、格式美观、图表数量加分。
6. critic 不得改写正文，只能给 fix 建议；fix 内示意性改写 ≤1 句。
7. 每条 finding 必须可定位（P-ID）、可反驳（`disproof`）、可执行（`fix`）、映射到 A1–A9。
