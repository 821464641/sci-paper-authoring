# 05 · 一致性审计、双语同步与双格式工程

> 依据 `SKILL.md` §0 D4、§2 L0–L1、§4 账本、§5 规则族。P-ID 形态与账本字段见 `02-ledgers.md`；本文只定义**解析、对账、格式落地**。编号段 `R-*-10..19` 由本文占用。
>
> **路径与标签口径**：文中 `main.tex` 指 `manuscript/main.tex`（脚本同时搜索 `manuscript/` 与项目根）。`[machine-checkable]` 表示可机检类别，**不表示 `scribe_check.py` 已实现**；脚本已实现的子集见 `SKILL.md` §5，其余需按文中命令手动执行或扩展脚本。

## 0. 适用场景
- 时机：P3 每轮起草后、P5 每轮修订后、P6 终检前，按 §9 固定顺序各跑一次，顺序不可换。
- 目标：把"前后一致"降级为可枚举的集合比对；不判断文采。
- 前提与输出：每段有 P-ID（无锚点先补，不进审计）；计数写进 gate report，`locus` 一律填 P-ID。
## 1. P-ID 锚点：三种载体的写法与解析
| 载体 | 规范写法 | 解析正则 |
|---|---|---|
| LaTeX | 段落前独立一行 `% [P-012]` | `\[P-(\d{3})\]`；锚点行 `^\s*%[ \t]*\[P-\d{3}\]\s*$` |
| Markdown | 段落前独立一行 `<!-- [P-012] -->` | 同上；锚点行 `^\s*<!--\s*\[P-\d{3}\]\s*-->\s*$` |
| docx 书签 | 段首书签名 `P012` | `w:name="P(\d{3})"`，扫 `word/document.xml` |
| docx 隐藏文字 | 段首隐藏 run 文本 `[P-012]`（`w:vanish`） | `\[P-(\d{3})\]`，且该 run `font.hidden` 为真 |

```bash
dx() { python -c "import zipfile,sys;sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))" "$1" "$2"; }
grep -oP '\[P-\K\d{3}(?=\])' main.tex > pids.txt          # tex/md；docx 隐藏文字对 dx 输出用同一正则
dx paper.docx word/document.xml | grep -oP 'w:name="P\K\d{3}' | sort -n > pids.txt
grep -nP '^\s*%\s*\[P-\d{3}\]\s*\S' main.tex              # 锚点行后还有内容 → 标题被注释
```

- **R-STRUCT-10 唯一且单调**：同 ID 只出现一次，文档顺序严格递增；删段留空号、永不重排（重排 = 所有 findings 定位失效）。`[machine-checkable]` — `sort pids.txt | uniq -d` 空；`sort -n -c pids.txt` 退出码 0。
- **R-STRUCT-11 非孤儿**：两锚点之间必须有非空正文，只有空行/注释即孤儿。`[machine-checkable]`（切段后判 `strip()`）
- **R-STRUCT-12 形态唯一**：一份 docx 只用一种锚点；书签与隐藏文字混用会让同段计两次。`[machine-checkable]`
- **R-STRUCT-13 交叉引用不带方括号**：正文写 `见 P-012`，不写 `见 [P-012]`，否则被当成第二个锚点。`[machine-checkable]`
## 2. 五个账本与正文的同步协议
角色：drafter（写）、critic（只读，写入即污染、本轮 findings 作废）、script（只读）、human（裁决）。**账本是上游，正文是下游；顺序倒置必然让账本迁就正文。** 表中"越权禁止"列属流程约束，一律 `[human-judgment]`。

| 序 | 账本 | 更新者 | 时机（硬） | 必须同时写入 | 越权禁止 |
|---|---|---|---|---|---|
| 1 | claims.csv | drafter | 断言进正文之前 | claim_text、evidence_ids、status | critic 不得改 status |
| 2 | numbers.csv | drafter | 数字进正文之前 | value、unit、definition_source、used_in | 不得先写正文后补 |
| 3 | citations.csv | drafter | `\cite` 进稿之前 | verified=yes 需 doi 或 URL | 不得 cite 未入库 key |
| 4 | glossary.csv | drafter | 术语首次出现之前 | first_use=P-ID | 不得两种译名并存 |
| 5 | outline.md | drafter（P2 由 planner 建） | 每轮收尾 | 该节 status、实际字数 | 不得跳过前四本 |

冲突裁决（左 > 右，**只改右边**）：

- 数字：数据文件/脚本输出 > numbers.csv > 正文 > 摘要 > 图注；改数据文件须在 decision_log 记一行。`[machine-checkable]`
- 引用元数据：Crossref/DOI 解析 > citations.csv > 正文；术语：glossary.csv > 正文。`[machine-checkable]`
- claim 强度：numbers+citations 证据 > claims.csv.status > 正文谓词（降级谓词或标 unsupported）。`[machine-checkable]`

- **R-LEDGER-10 悬空 P-ID**：`used_in`/`first_use` 里每个 P-ID 必须真实存在。`[machine-checkable]` — 与 `pids.txt` 做 `comm -23`。
- **R-LEDGER-11 账本先于正文**：正文新增数字/引用必须在账本有对应行（`02-ledgers.md` 的 numbers 规则），不允许先写后补。`[machine-checkable]`
## 3. 数字口径与 single source of truth
- 单位：SI，数值与单位间一个空格。LaTeX 用 siunitx（v3 `\qty{42}{\percent}`，旧版 `\SI`）；裸 `%` 是注释符。`[machine-checkable]` — `grep -nP '\d\s*%' main.tex`：数字后直接 `%` 基本必为漏转义。中文单位词（秒/米/赫兹）只出现在术语解释，不进数据句。
- 有效数字：同一量在所有位置位数相同；`42.0 ± 0.3` 不写成 `42 ± 0.31`；CI 端点与点估计同精度。`[machine-checkable]`（字符串比对）
- **R-NUM-12 百分比基准**：必须写 relative / absolute，绝对差用 `pp`。合格 `+4.2 pp（绝对），+12.4%（相对 baseline）`；裸写"提升 12%"无基准即违规。`[machine-checkable]`（正则 + 基准词白名单，假阳性人工复核）
- CI 与误差棒：每个 `±`、`[a, b]`、阴影带都必须在图注或方法首处定义（`±1 SD over n=5 seeds`、`95% CI, bootstrap 1000`），且报告性能处写明 `n=`、seeds 数。`[machine-checkable]`（存在性）；定义是否恰当 `[human-judgment]`
- 舍入一致性：统一 `ROUND_HALF_UP`，脚本一次成型，禁二次手工舍入。Python 内建 `round()` 是 banker's rounding（`round(2.675, 2) == 2.67`），报表用 `Decimal("2.675").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`（= 2.68）；千分位在数学模式写 `$1{,}000$`。`[machine-checkable]`
- **R-NUM-15 宏化（SSOT）**：`numbers.csv` 生成 `generated/numbers.tex`（如 `\newcommand{\NRmse}{0.87}`，注释带 number_id）；同一 number_id 在正文出现 k 次就有 k 处引用同一宏，正文不得出现与账本 `value` 字节不一致的字面量。`[machine-checkable]`
- **R-NUM-16 白名单**：图表/公式/节编号、年份（`19xx|20xx`）、`Fig. 3`/`Eq. (2)` 不进 numbers.csv 但须匹配白名单，其余数字一律 R-NUM-01；docx 无宏，靠同一账本 + 字节比对。`[machine-checkable]`
## 4. 术语治理
`first_use` 填 P-ID 而非页码；`forbidden_variants` 必须覆盖拼写、大小写、连字符、中文译名四类变体。

- **R-TERM-10 一对一**：同一 `term_en` 只一行；同一 `term_cn` 只对应一个 `term_en`。`[machine-checkable]`
- **R-TERM-11 缩写首次出现**：`first_use` 段必须是"全称 (ABBR)"，全定义全文 ≤2 次（摘要、正文各一次）；定义后只用缩写，不再展开。`[machine-checkable]`
- **R-TERM-12 符号与缩写表完备**：编号公式的每个符号进 Notation；缩写表 = 正文缩写集合，表内零使用条目报。`[machine-checkable]`
- **R-TERM-13 中英锁定**：同一 P-ID 的 EN/CN 必须用 glossary 配对的 term，不得出现第二种译名。`[machine-checkable]`
- **R-TERM-14 符号语义唯一**：同一符号全局只有一个含义（`e` 不兼作误差与欧拉数）。`[human-judgment]`

```bash
grep -niP '\b(flying arm|UAV manipulator|aerial robot arm)\b' main.tex   # 英文按词边界
cut -d, -f1,2 ledgers/glossary.csv | sort -u | cut -d, -f1 | uniq -d       # 一英多中
grep -oP '[A-Za-z][A-Za-z\- ]{2,60}\s*\([A-Z]{2,10}s?\)' main.tex | grep -oP '\([A-Z]{2,10}' | sort | uniq -c | awk '$1>2'
```

中文变体无词边界，须先按最长匹配再比对，否则"模型"会命中"模型预测控制"。`[machine-checkable]`
## 5. 图表与公式
Label 只允许 `fig:|tab:|eq:|sec:|alg:|app:|supp:` + 小写单词。

```bash
grep -oP '\\label\{\K[^}]+' main.tex | grep -vP '^(fig|tab|eq|sec|alg|app|supp):[a-z0-9]+(?:[-:][a-z0-9]+)*$'
grep -oP '\\label\{\K[^}]+' main.tex | sort -u > labels.txt
grep -oP '\\(?:ref|eqref|autoref|cref|Cref)\{\K[^}]+' main.tex | tr ',' '\n' | sed 's/[[:space:]]//g' | sort -u > refs.txt
comm -23 refs.txt labels.txt   # 引用但无定义 → blocker
comm -13 refs.txt labels.txt   # 定义但从未引用（图/表报，公式可豁免）
```

- **R-STRUCT-14 引用完整性**：每个 `fig:`/`tab:` label 至少被引用一次，每个 ref 有对应 label；`\ref{fig:x}` 行号 < `\label{fig:x}` 行号（先引用后出现），编号顺序 = 首次引用顺序。`[machine-checkable]`
- **R-STRUCT-15 图注自足**：caption 独立说清 (a) 画的是什么 (b) 轴量与单位 (c) 数据条件 (d) 误差棒/阴影含义 (e) n 或种子数；缺一项即不自足。`[human-judgment]`
- **R-STRUCT-16 三线表**：`booktabs` 的 `\toprule/\midrule/\bottomrule`，禁竖线。`[machine-checkable]` — `grep -n '\\hline' main.tex`
- 公式：编号公式必须被引用（纯定义式在 outline 标注豁免）；`\label` 紧跟 `\begin{equation}`；多行用 `align` + 显式 `\nonumber`；符号进 Notation 由 R-TERM-12 兜底。`[machine-checkable]`
- 轴标签：`xlabel={$t$ (s)}`——量符号 + 空格 + 括号单位，不写 `Time(s)`。`[machine-checkable]` — `grep -nP '(x|y)label=\{[^}]*[A-Za-z]\(' main.tex`；docx 图内文字不可解析，只能目视 `[human-judgment]`。
## 6. 中英双语同步
`paper_en.*` 与 `paper_cn.*` 两个独立文件（推荐）；**两稿共用同一组 P-ID**。docx 单文件内嵌中英双节不推荐（锚点重复、样式互染）。

| # | 检查项 | 判据 | 规则 | 判定 |
|---|---|---|---|---|
| 1 | 段落 ID | 两稿 ID 列表 diff 为空，顺序一致 | R-BILING-10 | machine-checkable |
| 2 | 段落长度比 | 每段 CN 字数/EN 词数在中位数 ±40% 内，超界=漏译或扩写 | R-BILING-11 | machine-checkable |
| 3 | 数字与单位 | 每段数字集合相等（`%`↔`\%`、`±`↔`\pm` 归一化），单位与精度相同（含 `pp` 与 `%` 之别） | R-BILING-12 | machine-checkable |
| 4 | 引用 | `\cite` key 集合相等，共用一份 bib | R-BILING-13 | machine-checkable |
| 5 | 图表 | `fig:`/`tab:` label 集合与编号一致 | R-BILING-14 | machine-checkable |
| 6 | 贡献/结论/局限列表 | 条数相等、顺序一致、第 i 条中英对应；局限与未来工作不一边加码 | R-BILING-15 | machine-checkable（条数）+ human-judgment（对应/加码） |
| 7 | hedging | 同一 P-ID 谓词等级差为 0 | R-BILING-16 | machine-checkable |
| 8 | 极性 | 否定词计数相等（not/no/never ↔ 不/未/无/非/没有） | R-BILING-17 | machine-checkable |
| 9 | 术语 | 命中 glossary 配对，无第二种译名 | R-BILING-18 | machine-checkable |

hedging 阶梯（同一断言两稿必须同级）：5 `demonstrates`→证明 > 4 `shows/indicates`→表明/显示 > 3 `suggests`→提示 > 2 `may/can`→可能 > 1 `might/could`→或许/尚不清楚。`[machine-checkable]`（词表计分，反语人工复核）

脚本已实现的 `R-BILING-01`（P-ID 对齐）与 `R-BILING-02`（逐 P-ID 数字一致）是本表的精简子集；`R-BILING-10..18` 需按上表逐项人工或另写检查。

```bash
diff <(grep -oP '\[P-\K\d{3}(?=\])' paper_en.tex | sort -u) \
     <(grep -oP '\[P-\K\d{3}(?=\])' paper_cn.tex | sort -u)   # 空 = 对齐
```
## 7. LaTeX 工程
| 环节 | 命令 | 判据 |
|---|---|---|
| 编译 | `latexmk -pdf -file-line-error -interaction=nonstopmode -halt-on-error -synctex=1 main.tex` | 退出码 0 |
| 中文稿 | `latexmk -xelatex …` + `ctex` | 同上；pdfLaTeX 不排中文 |
| 手动链 | pdflatex → `bibtex main` → pdflatex ×2（biblatex 用 `biber`） | `.blg` 无 error |

```bash
iconv -f UTF-8 -t UTF-8 main.tex > /dev/null && echo UTF-8-OK
head -c 3 main.tex | python -c "import sys;print(sys.stdin.buffer.read().hex())"   # efbbbf = 有 BOM，必须删
grep -nE '^[^:]+\.tex:[0-9]+:' main.log                  # 需 -file-line-error
grep -nE 'Citation .* undefined|Reference .* undefined|multiply-defined' main.log
grep -n "I didn't find a database entry" main.blg
grep -c 'Overfull \\hbox' main.log                        # 阈值：单行 ≤5 处
grep -oP '\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{\K[^}]*' main.tex | tr ',' '\n' | sed 's/[[:space:]]//g' | grep -v '^$' | sort -u > cited.txt
grep -oP '^@[a-zA-Z]+\{\K[^,]+' refs.bib | sort -u > defined.txt
comm -23 cited.txt defined.txt   # cite 了但 bib 没有 → blocker
comm -13 cited.txt defined.txt   # bib 有但从未 cite → 删除或补引
```

| 报错 | 根因 | 处置 |
|---|---|---|
| `Undefined control sequence` | 宏/包未载或拼错 | 按行号查，补 `\usepackage` |
| `Missing $ inserted` | 文本里有 `_` `^` `&` `%` `#` | 转义或进数学模式 |
| `File 'x.sty' not found` | 发行版缺包 | `tlmgr install x`（TeX Live） |
| `Citation 'k' undefined` | bib 无此 key 或没跑 bibtex | 补条目后重跑完整链（至少两遍） |
| `Unicode character … not set up` | pdfLaTeX 遇 UTF-8 特殊字符 | 换 XeLaTeX，或改 ASCII 写法（`--`、`\%`） |
## 8. Word / docx 工程
- 样式：只用内置 `Heading 1–3`，禁"加粗 + 大字号"伪标题；标题编号绑多级列表到样式层，不手打"3.1"。`[machine-checkable]`
- 交叉引用：图/表/式/节全部用 `REF` 域；手打"图 3"在插图后必错；交付前搜 `Error! Reference source not found` 必须为 0。`[machine-checkable]`
- 修订与批注：`w:ins`、`w:del`、`w:commentReference` 计数必须为 0（关闭修订模式 ≠ 修订已接受）。`[machine-checkable]`
- 公式：必须 OMML（`<m:oMath>`），禁截图与 MathType 残留；编号用 `#(1)` 制表位或三列表格右对齐。`[machine-checkable]`
- 参考文献：Zotero/EndNote 域（`ADDIN ZOTERO_ITEM` / `ADDIN EN.CITE`），按刊要求决定是否 unlink；文内引用数 = 文末条目数。`[machine-checkable]`
- 中英混排：西文 `Times New Roman`，中文显式设 `w:eastAsia`（宋体/思源宋体），避免中文落到西文字体；段首缩进用 `w:firstLineChars="200"` 而非空格；全角标点只用于中文段。`[machine-checkable]`
- 隐藏锚点：`w:vanish` 文本不打印但会随文件外传；投稿版保留以便返修定位，须确认 PDF 中不可见（docx XML 提取统一用 §1 的 `dx()`）。`[human-judgment]`

```bash
dx paper.docx word/document.xml | grep -oE '<w:(ins|del) ' | wc -l            # 期望 0
dx paper.docx word/document.xml | grep -o '<w:commentReference ' | wc -l      # 期望 0
dx paper.docx word/document.xml | grep -o 'Error! Reference source not found' | wc -l
dx paper.docx word/document.xml | grep -o '<m:oMath' | wc -l                  # 应 = 公式数
dx paper.docx word/document.xml | grep -oE '(TODO|TBD|XXX|FIXME|\?\?)' | wc -l
dx paper.docx word/styles.xml | grep -c 'w:eastAsia'                          # 应 > 0
```

交付前 15 项检查：

1. **[machine-checkable]** 仅用 Heading 1–3，无伪标题。
2. **[machine-checkable]** TOC 可更新，无 `Error`。
3. **[machine-checkable]** 图表式节全部为域引用，无手打编号。
4. **[machine-checkable]** `Error! Reference source not found` = 0。
5. **[machine-checkable]** `w:ins`/`w:del` = 0，修订已全部接受。
6. **[machine-checkable]** 批注 = 0（或已解决并删除）。
7. **[machine-checkable]** 无 TODO/TBD/XXX/?? 占位。
8. **[machine-checkable]** 公式为 OMML，编号右对齐，数量与正文一致。
9. **[machine-checkable]** 图为图注在下、表为表题在上，编号连续。
10. **[machine-checkable]** 表格三线，无竖线、无底纹。
11. **[machine-checkable]** 参考文献域完整或已按刊要求 unlink。
12. **[machine-checkable]** 文内引用数 = 文末条目数。
13. **[human-judgment]** 中文无豆腐块（eastAsia 字体已装且生效）。
14. **[human-judgment]** 版式（页边距/字号/行距/栏数）符合目标模板。
15. **[human-judgment]** 导出 PDF 目视：无溢出、无跨页断图、无孤行。
## 9. 审计执行顺序与判定
| 序 | 级别 | 判据 | 来源 | 失败动作 | 阻断 |
|---|---|---|---|---|---|
| 1 | L0 编译 | `latexmk` exit 0；undefined/multiply-defined = 0；docx 可解析 | §7、§8 | 修到全绿 | 阻断 L1 与 L3 |
| 2 | L1 账本 | P-ID 唯一/单调/对齐；数字 ⊆ numbers.csv；cite ⊆ bib；无禁用变体 | §1–§6 | 出 mismatch 清单（每条带 P-ID） | 阻断 L3 |
| 3 | L2 结构 | 章节齐、每节有 reader_question、claim 有 evidence、图表被引用 | 03、06 | 修结构 | 阻断 L3 |
| 4 | L3 rubric | 独立 critic 打分，findings 可定位 | 04 | 出 findings | 不阻断，进 P5 |

- L0 未过 → 不得产出 L1 报告，更不得进 L3（给自相矛盾的稿子打文采分是作弊）。`[machine-checkable]`
- L1 计数 > 0 → 不进 L3；报告逐条给 P-ID 与账本行号，禁止"整体一致性良好"。通过判据：L0 exit 0；L1 的 undefined citation、undefined reference、ledger mismatch 三项为 0；L2 缺项 0。`[machine-checkable]`
- L3 findings 不得回补 L1 的缺陷判定；L2 缺项可带 waiver 进 L3，并写入 gate report 的 `waivers`。`[human-judgment]`
## 反模式
- 正文手打数字（摘要 42.0%、结果节 42%）→ 宏化 + 账本比对。
- 一个 P-ID 覆盖两段 → findings 漂移、双语错位；一段一 ID。
- 中文稿升格（EN "may improve" → CN "显著提升"）→ hedging 同级。
- 图注写"如图所示" → 读者离开正文读不懂；按自足五要素写。
- `round()` 直接格式化、docx 手打"图 3"、交付版残留 `w:ins` → 分别用 `Decimal`、REF 域、计数检查。
- 先正文后账本 → 账本迁就错误正文；ledger-first。
## 最小示例
```latex
% [P-031]
末端 RMSE 为 \NRmse\,m（95\% CI $[0.81,\,0.93]$，$n=5$），较 baseline 下降 4.2\,pp（绝对）。
```
```csv
N13,0.87,m,"results/exp3.csv 第 5 列，末端位置 RMSE",P-031;T2,consistent,"n=5, 95% CI [0.81,0.93]"
N14,4.2,pp,"N13 与 N12 的绝对差（N12=0.91 m）",P-031,consistent,"绝对差单独一条，不复用百分比值"
```

中文稿同一 P-ID 必须写 `0.87 m`、`4.2 个百分点`、`n=5`，hedging 同等级；任一不等 → R-BILING-12/16。
