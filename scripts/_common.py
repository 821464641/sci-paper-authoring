"""Shared utilities for sci-paper-authoring scripts.

Standard library only. No network, no model calls.
"""
from __future__ import annotations

import csv
import json
import re
import zipfile
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Iterable

P_ID_RE = re.compile(r"\[P-(\d{3})\]")
CITE_TEX_RE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])*\{([^}]*)\}")
CITE_MD_RE = re.compile(r"\[@([A-Za-z0-9_:\-]+)\]")
SECTION_TEX_RE = re.compile(r"\\section\*?(?:\[([^\]]*)\])?\{([^}]*)\}")
SECTION_MD_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$", re.MULTILINE)
HEADING_LINE_RE = re.compile(r"^#{1,3}\s+\S")
NUM_UNIT_RE = re.compile(
    r"(?<![A-Za-z0-9_.\^])(-?\d+(?:\.\d+)?)\s*(%|m/s|ms|mm|cm|毫米|厘米|米|秒|赫兹|牛|千克|瓦|"
    r"trials?|trajectories|seeds?|baselines?|subjects?|samples?|runs?|repetitions?|epochs?|"
    r"steps?|times?|条|次|组|个|例|名|台|篇|m|s|deg|°|Hz|N|kg|W|K|bar|kPa|MPa)"
    r"(?![A-Za-z0-9_])"
)
SCI_RE = re.compile(
    r"(\d+(?:\.\d+)?)\s*[×xX]\s*10\s*\^?\s*\{?(\d+)\}?\s*([A-Za-z%°/]+|毫米|厘米|米|秒|赫兹|牛|千克|瓦)?"
)
SI_RE = re.compile(r"\\(?:qty|SI|num)\{([^{}]*)\}\{([^{}]*)\}")
FW_TRANS = str.maketrans("０１２３４５６７８９．％／", "0123456789.%/")
CN_DIGITS = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
             "六": 6, "七": 7, "八": 8, "九": 9}
CN_PERCENT_RE = re.compile(r"百分之([零一二三四五六七八九十百]+|\d+(?:\.\d+)?)")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?。！？])\s+")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
LABEL_RE = re.compile(r"\\label\{([^}]*)\}")
REF_RE = re.compile(r"\\(?:ref|eqref|autoref|cref|Cref)\{([^}]*)\}")
BIB_KEY_RE = re.compile(r"@\w+\s*\{\s*([^,\s]+)\s*,")
BOOKMARK_RE = re.compile(r'<w:bookmarkStart[^>]*w:name="P-?(\d{3})"')

SECTIONS_ALIASES = {
    "摘要": "abstract", "引言": "introduction", "前言": "introduction",
    "相关工作": "related work", "方法": "method", "方法论": "method",
    "实验": "experiments", "结果": "results", "讨论": "discussion",
    "结论": "conclusion", "背景": "background", "总结": "conclusion",
}

UNIT_TOKENS = [
    (r"\\percent", "%"), (r"\\kilo\s*\\gram", "kg"), (r"\\kilogram", "kg"),
    (r"\\metre", "m"), (r"\\meter", "m"), (r"\\second", "s"),
    (r"\\newton", "N"), (r"\\hertz", "Hz"), (r"\\per", "/"),
    (r"\\square", "2"), (r"\\cubed", "3"), (r"\\degreeCelsius", "°C"),
]

LEDGER_SCHEMAS = {
    "claims.csv": ["claim_id", "section", "claim_text", "claim_type", "evidence_ids", "status", "risk", "notes"],
    "citations.csv": ["cite_key", "doi", "title", "year", "venue", "used_in", "supports_claims", "verified", "notes"],
    "numbers.csv": ["number_id", "value", "unit", "definition_source", "used_in", "status", "notes"],
    "glossary.csv": ["term_en", "term_cn", "definition", "first_use", "forbidden_variants", "notes"],
}

SEVERITY = {
    "R-LEDGER-01": "blocker", "R-LEDGER-02": "major", "R-LEDGER-03": "minor",
    "R-CITE-01": "blocker", "R-CITE-02": "minor", "R-CITE-03": "major", "R-CITE-05": "blocker",
    "R-NUM-01": "blocker", "R-NUM-02": "major", "R-NUM-03": "minor",
    "R-TERM-01": "major",
    "R-STRUCT-01": "blocker", "R-STRUCT-02": "blocker", "R-STRUCT-03": "major", "R-STRUCT-04": "major",
    "R-PROSE-01": "major", "R-PROSE-02": "minor", "R-PROSE-03": "minor",
    "R-PROSE-04": "major", "R-PROSE-05": "major",
    "R-BILING-01": "blocker", "R-BILING-02": "blocker",
    "R-HACK-02": "major",
    "R-GATE-01": "blocker", "R-GATE-02": "major",
}

EVIDENCE_TOKEN_RE = re.compile(
    r"^(?:[NCATF]-?\d+|E-?\d+|eq\.?\s?\d+|[a-z][A-Za-z0-9_:\-]*\d{4}[a-z]?)$")


@dataclass
class Finding:
    rule: str
    severity: str
    locus: str
    message: str
    fix: str = ""
    source: str = "script"

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Paragraph:
    pid: str
    text: str
    index: int = 0


def load_csv(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def ledger(path: Path) -> list[dict]:
    return load_csv(path)


def cell(row: dict, key: str) -> str:
    return (row.get(key) or "").strip()


def split_list(value: str) -> list[str]:
    return [p.strip() for p in re.split(r"[;,|]", value or "") if p.strip()]


def read_any(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".docx":
        return _read_docx(path)
    return path.read_text(encoding="utf-8-sig", errors="replace")


def _read_docx(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as zf:
            xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
    except (KeyError, zipfile.BadZipFile, OSError):
        return ""
    out: list[str] = []
    for block in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        style = re.search(r'<w:pStyle w:val="([^"]+)"', block)
        text = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", block, re.S))
        text = (text.replace("&amp;", "&").replace("&lt;", "<")
                    .replace("&gt;", ">").replace("&quot;", '"'))
        level = 0
        if style and style.group(1).lower().startswith("heading"):
            num = re.search(r"(\d+)", style.group(1))
            level = int(num.group(1)) if num else 1
        bm = BOOKMARK_RE.search(block)
        prefix = f"[P-{bm.group(1)}] " if bm else ""
        body = text.strip()
        if level:
            out.append("#" * max(1, min(3, level)) + " " + body)
        elif body or prefix:
            out.append(prefix + body)
    return "\n\n".join(out)


TEX_HINT = re.compile(r"\\documentclass|\\begin\{document\}|\\section\*?\{")


def is_tex(text: str) -> bool:
    return bool(TEX_HINT.search(text))


def strip_tex_comments(text: str) -> str:
    """Remove LaTeX comments (unescaped %) but keep P-ID marker lines."""
    out = []
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"%\s*\[P-\d{3}\]", stripped):
            out.append(stripped)
        else:
            out.append(re.sub(r"(?<!\\)%.*$", "", line).rstrip())
    return "\n".join(out)


def paragraphs(text: str) -> list[Paragraph]:
    if is_tex(text):
        text = strip_tex_comments(text)
    result: list[Paragraph] = []
    current: str | None = None
    buf: list[str] = []

    def flush() -> None:
        if current is not None and any(x.strip() for x in buf):
            body = " ".join(x.strip() for x in buf if x.strip())
            result.append(Paragraph(current, body, len(result)))

    for line in text.splitlines():
        if HEADING_LINE_RE.match(line.strip()):
            continue
        m = P_ID_RE.search(line)
        if m:
            flush()
            current = f"P-{m.group(1)}"
            buf = []
            rest = line[m.end():].strip()
            if rest:
                buf.append(rest)
            continue
        if current is None:
            continue
        if not line.strip():
            if buf:
                flush()
                current, buf = None, []
            continue
        buf.append(line)
    flush()
    return result


def sections(text: str) -> list[tuple[str, str]]:
    """Return (heading, body) pairs. Handles LaTeX \\section and Markdown ##."""
    if is_tex(text):
        text = strip_tex_comments(text)
        text = re.sub(r"\\begin\{abstract\}(?:\[[^\]]*\])?", r"\\section*{Abstract}", text)
        text = re.sub(r"\\end\{abstract\}", "", text)
    marks: list[tuple[int, int, str]] = []
    for m in SECTION_TEX_RE.finditer(text):
        name = (m.group(1) or m.group(2) or "").strip()
        marks.append((m.start(), m.end(), name))
    for m in SECTION_MD_RE.finditer(text):
        if len(m.group(1)) <= 3:
            marks.append((m.start(), m.end(), m.group(2).strip()))
    marks.sort()
    out = []
    for i, (_start, stop, name) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(text)
        out.append((name, text[stop:end]))
    return out


IGNORE_HEADINGS = {"title", "标题", "author", "authors", "keywords", "关键词", "running title"}


def norm_heading(name: str) -> str:
    raw = re.sub(r"^[\d.)\s、]+", "", name.strip())
    if raw.lower() in IGNORE_HEADINGS or raw in IGNORE_HEADINGS:
        return ""
    if raw in SECTIONS_ALIASES:
        return SECTIONS_ALIASES[raw]
    low = raw.lower()
    if low in SECTIONS_ALIASES:
        return SECTIONS_ALIASES[low]
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", " ", low).strip()


def sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_SPLIT_RE.split(re.sub(r"\s+", " ", text)) if s.strip()]


def word_count(text: str) -> int:
    latin = len(re.findall(r"[A-Za-z][A-Za-z\-']*", text))
    cjk = len(CJK_RE.findall(text))
    return latin + cjk


def cjk_ratio(text: str) -> float:
    cjk = len(CJK_RE.findall(text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return cjk / max(1, cjk + latin)


COUNT_UNITS = {
    "trajectory", "trajectories", "trial", "trials", "seed", "seeds", "baseline", "baselines",
    "subject", "subjects", "sample", "samples", "run", "runs", "repetition", "repetitions",
    "time", "times", "epoch", "epochs", "step", "steps",
    "条", "次", "组", "个", "例", "名", "台", "篇",
}


CN_UNIT_MAP = {"毫米": "mm", "厘米": "cm", "米": "m", "秒": "s", "赫兹": "hz",
               "牛": "n", "千克": "kg", "瓦": "w"}


def canon_unit(unit: str) -> str:
    value = (unit or "").strip().lower()
    value = CN_UNIT_MAP.get(value, value)
    return "count" if value in COUNT_UNITS else value


def _norm_unit(unit: str) -> str:
    for pattern, repl in UNIT_TOKENS:
        unit = re.sub(pattern, repl, unit)
    return re.sub(r"[{}\\ ]", "", unit) or "?"


def cn_to_num(text: str) -> int | float | None:
    if re.fullmatch(r"\d+(?:\.\d+)?", text):
        return float(text)
    total = section = num = 0
    for ch in text:
        if ch in CN_DIGITS:
            num = CN_DIGITS[ch]
        elif ch == "十":
            section += (num or 1) * 10
            num = 0
        elif ch == "百":
            section += (num or 1) * 100
            num = 0
        else:
            return None
    return section + num


def expand_cn_percent(text: str) -> str:
    def repl(m: re.Match) -> str:
        value = cn_to_num(m.group(1))
        return f"{value:g}%" if value is not None else m.group(0)
    return CN_PERCENT_RE.sub(repl, text)


def numbers_in(text: str) -> list[tuple[float, str, str]]:
    text = expand_cn_percent(text)
    text = text.translate(FW_TRANS).replace("\\%", "%").replace("~", " ")
    text = re.sub(r"\\[,;:]", " ", text)
    found: list[tuple[float, str, str]] = []
    for m in SCI_RE.finditer(text):
        ctx = text[max(0, m.start() - 40):m.end() + 20].strip()
        try:
            value = float(m.group(1)) * 10 ** int(m.group(2))
        except ValueError:
            continue
        found.append((value, _norm_unit(m.group(3) or ""), ctx))
    text = SCI_RE.sub(" ", text)
    for m in SI_RE.finditer(text):
        ctx = text[max(0, m.start() - 40):m.end() + 20].strip()
        unit = _norm_unit(m.group(2))
        for value in re.findall(r"-?\d+(?:\.\d+)?", m.group(1)):
            found.append((float(value), unit, ctx))
    text = SI_RE.sub(" ", text)
    for m in NUM_UNIT_RE.finditer(text):
        start = max(0, m.start() - 12)
        prefix = text[start:m.start()]
        if re.search(r"(Fig|Table|Eq|Section|Ref|P-|R-|C-|N-|No\.?)\s*$", prefix, re.IGNORECASE):
            continue
        found.append((float(m.group(1)), m.group(2), text[max(0, m.start() - 40):m.end() + 20].strip()))
    return found


def to_float(value: str) -> float | None:
    cleaned = re.sub(r"[^\d.\-]", "", value or "")
    try:
        return float(cleaned)
    except ValueError:
        return None


def pids_of(value: str) -> list[str]:
    return re.findall(r"P-\d{3}", value or "")


def labels_of(text: str) -> list[str]:
    return LABEL_RE.findall(text or "")


def refs_of(text: str) -> list[str]:
    out = []
    for m in REF_RE.finditer(text or ""):
        out.extend(x.strip() for x in m.group(1).split(",") if x.strip())
    return out


def cites_of(text: str) -> list[str]:
    out = []
    for m in CITE_TEX_RE.finditer(text or ""):
        out.extend(x.strip() for x in m.group(1).split(",") if x.strip())
    for m in CITE_MD_RE.finditer(text or ""):
        out.append(m.group(1))
    return out


def write_report(project: Path, findings: list[Finding], meta: dict) -> Path:
    reports = project / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    stamp = meta.get("stamp", "latest")
    payload = {"meta": meta, "counts": count_by_severity(findings),
               "findings": [f.to_dict() for f in findings]}
    path = reports / f"check_{stamp}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def count_by_severity(findings: Iterable[Finding]) -> dict:
    counts = {"blocker": 0, "major": 0, "minor": 0}
    for f in findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
    return counts
