# 投稿前检查清单（打印版）

## L0 形式

- [ ] LaTeX 编译无 error（latexmk 或 pdflatex×2+bibtex）
- [ ] 无未定义引用 `?`、无重复 bib key
- [ ] Word 可打开、交叉引用已更新、修订模式已接受
- [ ] 图片矢量优先、≥300 dpi、字体嵌入
- [ ] 页数/字数符合期刊上限
- [ ] UTF-8 编码，特殊符号正常

## L1 账本

- [ ] `scribe_check.py --strict` 退出码 0
- [ ] 所有引用 `verified=yes`
- [ ] 高风险 claim 无 `unsupported`
- [ ] 数字 100% 可追溯
- [ ] 术语统一，缩写首现有全称
- [ ] 图表均被正文引用
- [ ] 双语 P-ID 对齐（如适用）

## L2 结构

- [ ] 每节有 reader_question 且首段回答
- [ ] 缺口链完整
- [ ] 贡献列表对应 claim
- [ ] 方法可复现（假设/参数/符号/算法）
- [ ] 讨论不引入新结果，局限配对策
- [ ] 结论不重复摘要

## L3 质量

- [ ] critic 独立性 ≥ medium
- [ ] rubric 全维度打分
- [ ] 无 blocker；major 已处理
- [ ] 至少一次换 critic 复检

## L4 人工

- [ ] 贡献重要性
- [ ] novelty 边界
- [ ] 实验设计有效性
- [ ] 作者顺序/贡献/COI/基金
- [ ] 伦理与数据授权

## 投稿包

- [ ] Cover letter
- [ ] Highlights / graphical abstract
- [ ] 数据可用性声明
- [ ] 代码可用性
- [ ] 补充材料
- [ ] 推荐审稿人
- [ ] CRediT / ORCID
- [ ] 版权协议

## 引用抽查

- [ ] 抽查 ≥20% 或 ≥10 条
- [ ] DOI 可解析，标题/年份/作者一致
- [ ] 引用位置支撑该句
- [ ] 无引用堆砌、无异常自引
