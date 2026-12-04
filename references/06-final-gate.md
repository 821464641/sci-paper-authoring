# 06 · P6 投稿前终检

终检按 L0→L4 顺序执行。**前一层未通过，不得跳到下一层**。

## L0 形式与编译

- [ ] LaTeX：`latexmk -pdf` 或 `pdflatex → bibtex → pdflatex ×2` 无 error；warning 逐条确认。**这是 L0 的唯一定论证据，`scribe_check.py` 不替代编译。**
- [ ] `scribe_check.py` 已覆盖：`.tex` 结构可解析、`\ref`/`\label` 配对、`.bib` key 与 `\cite` 一致；未覆盖项需人工。
- [ ] `.bib` 可被 BibTeX 解析；无重复 key；无未定义引用（`?`）。
- [ ] Word：文档可打开、无损坏；样式标题层级正确；交叉引用可更新（Ctrl+A → F9）。
- [ ] 图片：矢量优先（PDF/EPS/SVG）；位图 ≥300 dpi；字体嵌入。
- [ ] 页面：目标模板页数/字数上限；行号（若期刊要求）；双栏/单栏正确。
- [ ] 编码 UTF-8；特殊字符（±, ×, ≈, °）在两种格式下均正常。

## L1 账本一致性

- [ ] `scribe_check.py --strict` 无 blocker/major（exit 0 或 1；minor 记入 gate report 并逐条说明处置）。
- [ ] `scribe_check.py --gate` 无 blocker/major（exit 0 或 1；`degraded` waiver 记入报告）。
- [ ] 所有 `verified=no` 的引用已处理（补 DOI 或删除）。
- [ ] 所有 `status=unsupported` 的高风险 claim 已降级表述或补证据。
- [ ] 正文数字 100% 可追到 `numbers.csv`。
- [ ] 术语 100% 命中 `glossary.csv` 首选词；缩写首次出现有全称。
- [ ] 图表编号连续；每个图表在正文至少被引用一次。
- [ ] 双语（若 `lang=both`）：P-ID 一一对应；数字、结论、贡献条数一致。

## L2 结构与论证

- [ ] 每个 section 有 `reader_question`，且首段回答它。
- [ ] 缺口链完整：领域现状 → 已有做法 → 其局限 → 本文如何不同。
- [ ] 贡献列表每条对应一个 `supported`/`partial` 的 claim。
- [ ] 方法可复现：假设、参数、符号表、算法步骤、超参搜索范围齐全。
- [ ] 结果每个小节回答一个明确问题；弱结果如实报告。
- [ ] 讨论不引入新结果；局限 ≥2 条且各配对策。
- [ ] 结论不重复摘要原句，不夸大。

## L3 质量（独立 critic）

- [ ] critic 独立性 ≥ `medium`（见 `04-adversarial-review.md`）。
- [ ] 人工抽检：decision log 声称的 critic 身份与新上下文可复现（`--gate` 只能验证文件，不能验证真实性）。
- [ ] rubric 全部维度已打分，无维度缺失。
- [ ] 无 blocker finding；major finding 已 accept 或 refute（refute 有证据）。
- [ ] 无"总体不错"类空话 finding。
- [ ] 至少一次"换 critic 复检"（防止单 critic 盲区）。

## L4 人工确认（用户签字）

- [ ] 贡献重要性：是否值得投这个期刊。
- [ ] novelty 边界：最近工作是否覆盖。
- [ ] 实验设计：对照是否公平、统计是否有效。
- [ ] 作者顺序、贡献声明、利益冲突、基金致谢。
- [ ] 伦理审批、数据授权、受试者同意（如适用）。
- [ ] 目标期刊匹配度与投稿类型。

## 投稿材料

- [ ] Cover letter：一句话贡献 + 与期刊契合点 + 未一稿多投声明。
- [ ] Highlights / graphical abstract（若要求）。
- [ ] 数据可用性声明（仓库链接或"可向作者索取"）。
- [ ] 代码可用性（匿名仓库或补充材料）。
- [ ] 补充材料目录与正文引用一致。
- [ ] 推荐审稿人（若要求，避免利益冲突）。
- [ ] 作者贡献（CRediT）与 ORCID。
- [ ] 版权/许可协议。

## 引用抽查（必做）

随机抽 ≥20% 或 ≥10 条（取大者）逐条核对：

1. DOI 可解析，标题、年份、作者与 `citations.csv` 一致。
2. 引用位置确实支撑该句断言（读摘要/结论确认）。
3. 无"引用堆砌"（同一句 5 篇以上且未区分贡献）。
4. 无自我引用异常集中。

抽查记录写入 `reports/citation_audit.md`，标注抽查比例与未通过条目。

## 双语同步 diff

| 检查项 | 方法 |
|---|---|
| 段落一一对应 | P-ID 集合差集为空 |
| 数字一致 | 两版所有数字对 `numbers.csv` 校验 |
| 结论一致 | 逐条比对 claim 的强度词（demonstrate vs suggest） |
| 贡献条数与顺序 | 人工比对 |
| 图表编号 | 两版一致 |
| 参考文献 | 同一 bib，顺序可不同但集合相同 |

## gate_report.md 模板

```markdown
# Gate Report — P6 Final
- date:
- target:
- independence: high | medium | degraded
- L0: pass/fail (details)
- L1: pass/fail (script exit code, counts by rule)
- L2: pass/fail
- L3: pass/fail (critic id, blocker/major/minor counts)
- L4: pending user sign-off
- waivers: [被跳过的检查及原因]
- residual_risks: [剩余风险]
- verdict: READY | NOT READY
```

**判定**：L0–L3 全 pass 且 L4 用户确认 → `READY`；任一 blocker → `NOT READY`，回到对应阶段。
