# 植入缺陷与期望发现

`sample-paper/` 是一份**故意写坏**的中英双语工程论文样例。用途：验证 `scripts/scribe_check.py` 的检出能力，以及 `references/` 中的规则是否可执行。

## 植入的 7 类缺陷

| # | 缺陷 | 位置 | 期望规则 | 严重度 |
|---|---|---|---|---|
| 1 | 摘要以 "In recent years…" / "近年来…" 空泛开头 | P-001 ×2 | `R-PROSE-01` | major |
| 2 | 引言连续 3 句无数字/引用/具体信息 | P-003 | `R-PROSE-02` | minor |
| 3 | 4 个并列 bullet 无递进 | Introduction itemize | `R-PROSE-03` | minor |
| 4 | "comprehensive and robust" 无证据 | P-002 | `R-PROSE-04` | major |
| 5 | 引言超字数预算（67 > 50×1.2） | Introduction | `R-PROSE-05` | major |
| 6 | 术语漂移 "flying arm" | P-004 | `R-TERM-01` | major |
| 7 | 引用 `wang2022` 正文有、账本无 | P-004 | `R-CITE-01` | blocker |
| 8 | 引用 `lee2023` 未核实；`brown2020` 从未使用 | citations.csv | `R-CITE-02` | minor |
| 9 | 正文 38% / 35% 未登记 | P-006 / P-001(zh) | `R-NUM-01` | blocker |
| 10 | 高风险 claim C3 无证据 | claims.csv | `R-STRUCT-02` | blocker |
| 11 | 正文有 "Ablation Study"，outline 无 | 全章 | `R-STRUCT-01` | blocker |
| 12 | 中英 P-ID 不对齐（缺 P-006、P-008） | zh | `R-BILING-01` | blocker |
| 13 | 中英数字不一致（42/38 vs 35） | numbers | `R-BILING-02` | blocker |
| 14 | 跨节近似重复句 | P-008 / P-010 | `R-HACK-02` | major |

## 不应误报的项

- `42%`、`0.87 m`、`8 m/s` 已在 `numbers.csv` 登记，不得报 `R-NUM-01`。
- `42\%` 中的 `%` 不得被当作 LaTeX 注释截断。
- 中文文本中的 `%` 不得被当作注释截断。
- 参考文献标题里的 "UAV manipulators" 不得触发 `R-TERM-01`（术语检查只扫正文）。

## 运行

```bash
python tests/run_tests.py
```

期望：`PASS`，退出码 0。测试包含三部分：
1. `sample-paper`：14 条必需规则全部检出，且不对已登记数字误报。
2. `clean-paper` / `clean-paper-2`：0 findings。后者专门覆盖常见假阳性（95% CI、robust controller、4 条贡献列表、无单位整数）。
3. docx smoke：若安装了 python-docx，则在临时目录生成含书签与行内锚点的 .docx，期望 0 findings（未安装时跳过）。

`scribe_check.py` 对 `sample-paper` 的退出码应为 2。
