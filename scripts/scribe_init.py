#!/usr/bin/env python3
"""Scaffold a sci-paper-authoring project.

Usage:
    python scribe_init.py --project ./paper --lang both --target tex
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HEADERS = {
    "claims.csv": "claim_id,section,claim_text,claim_type,evidence_ids,status,risk,notes\n",
    "citations.csv": "cite_key,doi,title,year,venue,used_in,supports_claims,verified,notes\n",
    "numbers.csv": "number_id,value,unit,definition_source,used_in,status,notes\n",
    "glossary.csv": "term_en,term_cn,definition,first_use,forbidden_variants,notes\n",
}

SECTIONS = [
    ("Abstract", 0.05), ("Introduction", 0.20), ("Method", 0.25),
    ("Results", 0.30), ("Discussion", 0.15), ("Conclusion", 0.05),
]

OUTLINE = """# Outline

- total_budget: 8000
- target_venue: <open>
- lang: {lang}

## Abstract
- purpose: 问题→方案→证据→价值
- reader_question: 这篇论文解决了什么、凭什么可信
- target_claims: C1
- word_budget: {abstract}
- status: draft

## Introduction
- purpose: 立靶、缺口链、贡献
- reader_question: 为什么现有做法不够、本文不同在哪
- target_claims: C2; C3
- word_budget: {intro}
- status: draft

## Method
- purpose: 可复现的描述
- reader_question: 我能否按文中步骤重现
- target_claims: C4
- word_budget: {method}
- status: draft

## Results
- purpose: 按疑问链给证据
- reader_question: 每个实验回答了什么
- target_claims: C1; C5
- word_budget: {results}
- status: draft

## Discussion
- purpose: 解释、边界、局限
- reader_question: 这些结果意味着什么、到哪里为止
- target_claims: C6
- word_budget: {disc}
- status: draft

## Conclusion
- purpose: 收束，不引入新信息
- reader_question: 一句话结论是什么
- target_claims: C1
- word_budget: {concl}
- status: draft
"""

INTAKE = """# Intake

- target_venue: <open>
- paper_type: <regular/letter/short>
- one_sentence_contribution: <open>
- core_claims: []
- nearest_works: []
- artifacts_ready: {{data: no, figures: no, code: no}}
- lang: {lang}
- format: {target}
- stage: blank
- deadline: <open>

## unknowns

| # | 未知项 | 已提问 | 用户答复 | 状态 |
|---|---|---|---|---|
| 1 | 目标期刊 | no | | open |
| 2 | 一句话贡献 | no | | open |

## constraints

- 字数上限:
- 图表上限:
- 参考文献风格:
- 保密要求:
"""

PLAN = """# Plan

## 1. Contribution statement

- 问题:
- 做法:
- 证据:

## 2. Section budget

| Section | Budget (words) | Hard cap |
|---|---|---|
| Abstract | | |
| Introduction | | |
| Method | | |
| Results | | |
| Discussion | | |
| Conclusion | | |

## 3. Acceptance criteria (must be checkable)

- [ ] 每个 section 有 reader_question，且首段回答它
- [ ] 所有正文数字可追到 numbers.csv
- [ ] 所有引用绑定至少 1 个 claim
- [ ] 术语 100% 命中 glossary 首选词
- [ ] L0 编译通过；L1 脚本退出码 0
- [ ] 独立 critic 完成且无 blocker

## 4. Risk register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| | | | |

## 5. Oracle split

```yaml
script: [compile, bib_parse, numbers, citations, glossary, structure, prose]
critic: [argument_strength, novelty_wording, hedging, section_flow]
human:  [importance, novelty_validity, experiment_design, venue_fit]
```
"""


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Scaffold a paper-writing project")
    ap.add_argument("--project", required=True, type=Path)
    ap.add_argument("--lang", default="en", choices=["en", "zh", "both"])
    ap.add_argument("--target", default="tex", choices=["tex", "docx", "md"])
    ap.add_argument("--total", type=int, default=8000)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    project: Path = args.project.resolve()
    for sub in ("ledgers", "manuscript", "reports"):
        (project / sub).mkdir(parents=True, exist_ok=True)

    written = []
    for name, header in HEADERS.items():
        path = project / "ledgers" / name
        if not path.exists() or args.force:
            path.write_text(header, encoding="utf-8")
            written.append(path)

    outline = OUTLINE.format(
        lang=args.lang,
        abstract=int(args.total * 0.05), intro=int(args.total * 0.20),
        method=int(args.total * 0.25), results=int(args.total * 0.30),
        disc=int(args.total * 0.15), concl=int(args.total * 0.05),
    )
    outline = outline.replace("total_budget: 8000", f"total_budget: {args.total}")
    for name, content in (("outline.md", outline), ("intake.md", INTAKE.format(lang=args.lang, target=args.target)),
                          ("plan.md", PLAN)):
        path = project / name
        if not path.exists() or args.force:
            path.write_text(content, encoding="utf-8")
            written.append(path)

    print(f"Project: {project}")
    for p in written:
        print(f"  created {p.relative_to(project)}")
    print("\nNext: fill intake.md unknowns (P0), then plan.md (P1).")
    print(f"Check: python scribe_check.py --project {project}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
