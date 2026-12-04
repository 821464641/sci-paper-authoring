# Plan 模板

> 复制到项目根目录的 `plan.md`，逐项填写。未填项在 P1 gate 前必须补全或标 `open` 并说明风险。

## 1. 贡献陈述（三句式，禁止形容词堆砌）

- 问题：<领域通行做法在本场景失效的具体机制>
- 做法：<一句话>
- 证据：<最强的一个数字或对照>

## 2. 章节预算

| Section | 目标字数 | 硬上限 | 对应 claims |
|---|---|---|---|
| Abstract | | ×1.1 | |
| Introduction | | ×1.2 | |
| Method | | ×1.2 | |
| Results | | ×1.2 | |
| Discussion | | ×1.2 | |
| Conclusion | | ×1.1 | |

## 3. 验收标准（每条必须可观测）

- [ ] 每个 section 有 reader_question，首段回答它
- [ ] 正文所有数字可追到 `ledgers/numbers.csv`
- [ ] 所有引用绑定 ≥1 个 claim，且 `verified=yes`
- [ ] 术语 100% 命中 `ledgers/glossary.csv` 首选词
- [ ] L0 编译通过；`scribe_check.py --strict` 退出码 0
- [ ] 独立 critic 完成（独立性 ≥ medium），无 blocker
- [ ] 双语 P-ID 集合相等（`lang=both` 时）

## 4. 风险登记

| 风险 | 概率 | 影响 | 对策 | 触发条件 |
|---|---|---|---|---|
| 核心 claim 缺对照 | | | | |
| 引用无法核实 | | | | |
| 双语分叉 | | | | |

## 5. 判定器分工

```yaml
script: [compile, bib_parse, numbers, citations, glossary, structure, prose]
critic: [argument_strength, novelty_wording, hedging, section_flow]
human:  [importance, novelty_validity, experiment_design, venue_fit]
```

## 6. 阶段计划

| 阶段 | 预计产出 | 依赖 | 停等确认 |
|---|---|---|---|
| P0 | intake.md | 用户答复 | 是 |
| P1 | plan.md | intake | 是 |
| P2 | outline + 账本种子 | plan | 是 |
| P3 | 初稿 + 账本 | skeleton | 是 |
| P4 | findings.jsonl | 初稿 + 独立 critic | 是 |
| P5 | 修订稿 + 报告 | findings | 是 |
| P6 | gate_report.md | 全部 | 是 |
