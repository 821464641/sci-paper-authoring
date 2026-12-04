#!/usr/bin/env python3
"""Regression tests.

1. planted-defect fixture: all required rules must fire, no known false positives
2. clean fixtures: zero findings
3. docx smoke test (skipped when python-docx is unavailable): zero findings
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from scribe_check import Checker  # noqa: E402

REQUIRED = {
    "R-PROSE-01", "R-PROSE-02", "R-PROSE-03", "R-PROSE-04", "R-PROSE-05",
    "R-TERM-01", "R-CITE-01", "R-CITE-02", "R-NUM-01",
    "R-STRUCT-01", "R-STRUCT-02", "R-BILING-01", "R-BILING-02", "R-HACK-02",
}

FORBIDDEN_FALSE_POSITIVES = [
    ("R-NUM-01", "P-007"),   # 0.87 m and 8 m/s are registered
    ("R-NUM-01", "P-002"),   # 42% is registered
]


def docx_smoke() -> bool:
    try:
        from docx import Document
        from docx.oxml import OxmlElement
        from docx.oxml.ns import qn
    except ImportError:
        print("docx smoke: skipped (python-docx not installed)")
        return True

    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "paper"
        (project / "manuscript").mkdir(parents=True)
        (project / "ledgers").mkdir()
        src = ROOT / "tests" / "fixtures" / "clean-paper"
        for f in (src / "ledgers").glob("*.csv"):
            shutil.copy(f, project / "ledgers" / f.name)
        shutil.copy(src / "outline.md", project / "outline.md")

        doc = Document()
        doc.add_heading("Abstract", level=1)
        p = doc.add_paragraph(); p.add_run("[P-001] ")
        p.add_run("Closed-loop co-design reduces the worst-case tracking error of a "
                  "1.2 kg aerial manipulator by 42% under 8 m/s wind.")
        doc.add_heading("Introduction", level=1)
        p = doc.add_paragraph()
        p.add_run("Open-loop optimization ignores disturbance, so controllers fail when "
                  "wind exceeds 6 m/s [@smith2024].")
        bm = OxmlElement("w:bookmarkStart")
        bm.set(qn("w:id"), "0"); bm.set(qn("w:name"), "P002")
        p._p.insert(0, bm)
        doc.add_heading("Method", level=1)
        p = doc.add_paragraph(); p.add_run("[P-003] ")
        p.add_run("We optimize controller and arm geometry jointly on 50 trajectories.")
        doc.add_heading("Results", level=1)
        p = doc.add_paragraph(); p.add_run("[P-004] ")
        p.add_run("The design lowers terminal error from 1.35 m to 0.87 m on platform A.")
        doc.save(project / "manuscript" / "paper.docx")

        findings = Checker(project).run()
        if findings:
            print(f"docx smoke: {len(findings)} unexpected findings")
            for f in findings:
                print(f"  {f.severity} {f.rule} {f.locus}: {f.message}")
            return False
        print("docx smoke: 0 findings")
        return True


def main() -> int:
    ok = True

    print("== planted-defect fixture ==")
    findings = Checker(ROOT / "tests" / "fixtures" / "sample-paper").run()
    found = {f.rule for f in findings}
    missing = REQUIRED - found
    false_pos = [f for f in findings if (f.rule, f.locus) in FORBIDDEN_FALSE_POSITIVES]
    print(f"findings total: {len(findings)}")
    print(f"required rules : {len(REQUIRED)}  detected: {len(REQUIRED & found)}")
    if missing:
        print("MISSING:", ", ".join(sorted(missing)))
        ok = False
    if false_pos:
        print("FALSE POSITIVES:")
        for f in false_pos:
            print(f"  {f.rule} {f.locus}: {f.message}")
        ok = False

    for name in ("clean-paper", "clean-paper-2"):
        print(f"== {name} ==")
        clean = Checker(ROOT / "tests" / "fixtures" / name).run()
        if clean:
            print(f"expected 0 findings, got {len(clean)}:")
            for f in clean:
                print(f"  {f.severity} {f.rule} {f.locus}: {f.message}")
            ok = False
        else:
            print("0 findings")

    ok = docx_smoke() and ok
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
