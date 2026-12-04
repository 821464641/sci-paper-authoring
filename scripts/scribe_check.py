#!/usr/bin/env python3
"""Deterministic L0-L2 checks for a sci-paper-authoring project.

Usage:
    python scribe_check.py --project ./paper [--strict] [--allow-partial] [--json]

Exit codes: 0 clean, 1 findings (major/minor), 2 blocker (or any finding with --strict).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _common import (  # noqa: E402
    BIB_KEY_RE, CITE_MD_RE, CITE_TEX_RE, EVIDENCE_TOKEN_RE, LEDGER_SCHEMAS,
    P_ID_RE, SEVERITY, Finding, canon_unit, cell, cjk_ratio, cites_of, count_by_severity,
    labels_of, ledger, norm_heading, numbers_in, paragraphs, pids_of, read_any,
    refs_of, sections, sentences, split_list, to_float, word_count, write_report,
)

FILLER_OPEN = re.compile(
    r"^(随着|近年来|近几年|In recent years|Recently|With the rapid development|"
    r"In the past decade|With the development)", re.IGNORECASE)
BARE_ADJ = re.compile(
    r"\b(novel|significant|comprehensive|robust|state-of-the-art|unprecedented|"
    r"powerful|effective|efficient)\b", re.IGNORECASE)
CN_BARE_ADJ = re.compile(r"(鲁棒|显著|全面|新颖|有效|强大|充分|丰富)")
CN_TECH = re.compile(r"(鲁棒控制|鲁棒稳定|有效载荷|显著性水平|显著水平|鲁棒优化)")
TECH_COLLOC = re.compile(
    r"\b(?:robust|effective|efficient)\s+(?:control|controller|stability|stabilization|"
    r"optimization|MPC|mass|stiffness|damping|gain|bandwidth|estimation|scheme|design)\b"
    r"|\bsignificant\s+figures\b", re.IGNORECASE)
LIST_LINE = re.compile(r"^\s*(?:[-*+]|\d+[.)]|\\item\b)\s*")
BOILERPLATE = re.compile(
    r"protocol|setup|as described|same (?:conditions|parameters|trajectory|protocol)|"
    r"see (?:Section|Sec\.)|协议|流程|设置|如上所述|相同条件", re.IGNORECASE)
STAT_CONST = re.compile(
    r"(?:95|90|99)\s*%\s*(?:CI|confidence|credible)|p\s*[<>=]\s*0?\.0\d|"
    r"significance level", re.IGNORECASE)
HEADING_MD = re.compile(r"^#{1,3}\s+\S")
GATE_FIELDS = {"finding_id", "rule", "dimension", "severity", "locus",
               "evidence", "fix", "disproof", "source"}


class Checker:
    def __init__(self, project: Path, allow_partial: bool = False, gate: bool = False) -> None:
        self.project = project
        self.allow_partial = allow_partial
        self.gate = gate
        self.findings: list[Finding] = []
        self.led = project / "ledgers"
        self.ms_dir = project / "manuscript"
        self.outline_path = project / "outline.md"
        self.raw: dict[str, str] = {}
        self.files: list[Path] = []
        self.paras: dict[str, list] = {}
        self.outline: list[dict] = []

    def add(self, rule: str, locus: str, message: str, fix: str = "",
            severity: str | None = None) -> None:
        self.findings.append(Finding(rule, severity or SEVERITY.get(rule, "minor"), locus, message, fix))

    # ---------- L0: files, schemas, tex artifacts ----------
    def check_structure_files(self) -> None:
        if not self.led.is_dir():
            if self.allow_partial:
                self.add("R-LEDGER-01", "project", "no ledgers/ (partial mode)",
                         "run scribe_init.py", severity="minor")
            else:
                self.add("R-LEDGER-01", "project", "missing ledgers/ directory", "run scribe_init.py")
            return
        for name, header in LEDGER_SCHEMAS.items():
            path = self.led / name
            if not path.exists():
                self.add("R-LEDGER-01", name, f"missing ledger {name}", "create from template",
                         severity="minor" if self.allow_partial else None)
                continue
            with path.open("r", encoding="utf-8-sig", newline="") as fh:
                first = fh.readline().strip().split(",")
            missing = [h for h in header if h not in first]
            if missing:
                self.add("R-LEDGER-01", name, f"missing columns: {missing}", f"add columns {missing}")
            if not ledger(path) and not self.allow_partial:
                self.add("R-LEDGER-01", name, "ledger is empty", "populate or mark as not applicable")
        if not self.outline_path.exists():
            self.add("R-STRUCT-01", "outline", "missing outline.md", "create outline")

    def load_manuscripts(self) -> None:
        exts = {".tex", ".md", ".docx"}
        ms_dir_files = []
        if self.ms_dir.is_dir():
            ms_dir_files = [p for p in sorted(self.ms_dir.glob("*"))
                            if p.is_file() and p.suffix.lower() in exts]
        root_files = [p for p in sorted(self.project.glob("*"))
                      if p.is_file() and p.suffix.lower() in exts]
        candidates = ms_dir_files or root_files
        seen: set[Path] = set()
        skip_names = {"outline.md", "plan.md", "intake.md", "readme.md", "report.md",
                      "decision_log.md", "gate_report.md", "script_report.md",
                      "review_brief.md", "self_review.md"}
        for path in candidates:
            if path.name.startswith(("._", "~")) or path.name.lower() in skip_names:
                continue
            if path in seen:
                continue
            seen.add(path)
            text = read_any(path)
            lang = self._lang_of(path, text)
            if lang in self.raw:
                self.add("R-STRUCT-01", path.name, f"duplicate manuscript for lang={lang}",
                         "keep one file per language")
                continue
            self.files.append(path)
            self.raw[lang] = text
            self.paras[lang] = paragraphs(text)
            if not text.strip():
                self.add("R-STRUCT-01", path.name, "manuscript is empty or unreadable")
        if not self.raw:
            self.add("R-STRUCT-01", "manuscript", "no manuscript file (.tex/.md/.docx)", "add manuscript")

    @staticmethod
    def _lang_of(path: Path, text: str) -> str:
        name = path.name.lower()
        if re.search(r"(?:^|[._\-])(?:zh|cn)(?:[._\-]|$)", name):
            return "zh"
        if re.search(r"(?:^|[._\-])en(?:[._\-]|$)", name):
            return "en"
        return "zh" if cjk_ratio(text) > 0.25 else "en"

    def check_tex_artifacts(self) -> None:
        tex_files = [p for p in self.files if p.suffix.lower() == ".tex"]
        if not tex_files:
            return
        text = "\n".join(read_any(p) for p in tex_files)
        labels = set(labels_of(text))
        refs = set(refs_of(text))
        for missing in sorted(refs - labels):
            self.add("R-STRUCT-04", "tex", f"reference to undefined label '{missing}'",
                     "add the label or remove the reference")
        fig_tab = {x for x in labels if x.startswith(("fig:", "tab:"))}
        for unused in sorted(fig_tab - refs):
            self.add("R-STRUCT-04", unused, "figure/table label never referenced", "cite it in text or delete")
        bibs = list(self.project.glob("**/*.bib"))
        cited = set(cites_of(text))
        if bibs:
            defined: set[str] = set()
            for bib in bibs:
                defined |= set(BIB_KEY_RE.findall(read_any(bib)))
            for key in sorted(cited - defined):
                self.add("R-CITE-05", key, "citation key not found in any .bib file",
                         "add the bib entry or fix the key")
        elif cited:
            self.add("R-CITE-02", "tex", "citations used but no .bib file; cannot verify keys",
                     "add .bib or confirm inline bibliography manually")

    # ---------- L1: claims / citations / numbers / glossary ----------
    def _pid_texts(self) -> dict[str, str]:
        return {p.pid: p.text for paras in self.paras.values() for p in paras}

    def check_claims(self) -> None:
        rows = ledger(self.led / "claims.csv")
        numbers_exist = (self.led / "numbers.csv").exists()
        known = {to_float(cell(r, "value")) for r in ledger(self.led / "numbers.csv")
                 if to_float(cell(r, "value")) is not None}
        number_ids = {cell(r, "number_id") for r in ledger(self.led / "numbers.csv")}
        claim_ids = {cell(r, "claim_id") for r in rows}
        cite_keys = {cell(r, "cite_key") for r in ledger(self.led / "citations.csv")}
        seen = set()
        for i, row in enumerate(rows, start=2):
            cid = cell(row, "claim_id")
            if not cid:
                self.add("R-LEDGER-01", f"claims.csv:{i}", "empty claim_id", "assign C<n>")
            if cid in seen:
                self.add("R-LEDGER-01", f"claims.csv:{i}", f"duplicate claim_id {cid}")
            seen.add(cid)
            status = cell(row, "status").lower()
            risk = cell(row, "risk").lower()
            if status == "supported" and not split_list(cell(row, "evidence_ids")):
                self.add("R-STRUCT-02", cid, "status=supported but evidence_ids empty", "add evidence or downgrade")
            if status == "unsupported" and risk == "high":
                self.add("R-STRUCT-02", cid, "high-risk claim is unsupported", "add evidence or soften claim")
            for ev in split_list(cell(row, "evidence_ids")):
                if not EVIDENCE_TOKEN_RE.match(ev):
                    self.add("R-LEDGER-03", cid, f"unrecognized evidence id '{ev}'",
                             "use N12/C1/F3/T2/E1/cite_key form")
                    continue
                if re.fullmatch(r"N-?\d+", ev) and numbers_exist and ev not in number_ids:
                    self.add("R-LEDGER-02", cid, f"evidence '{ev}' not found in numbers.csv")
                elif re.fullmatch(r"C-?\d+", ev) and claim_ids and ev not in claim_ids:
                    self.add("R-LEDGER-02", cid, f"evidence '{ev}' not found in claims.csv")
                elif re.fullmatch(r"[a-z][A-Za-z0-9_:\-]*\d{4}[a-z]?", ev) and cite_keys \
                        and ev not in cite_keys:
                    self.add("R-LEDGER-02", cid, f"evidence '{ev}' not found in citations.csv")
            for value, unit, _ctx in numbers_in(cell(row, "claim_text")):
                if numbers_exist and value not in known:
                    self.add("R-NUM-02", cid, f"claim uses {value:g}{unit} absent from numbers.csv",
                             "register the number or fix the claim")

    def check_citations(self) -> None:
        rows = ledger(self.led / "citations.csv")
        keys = {cell(r, "cite_key"): r for r in rows if cell(r, "cite_key")}
        claims_exist = (self.led / "claims.csv").exists()
        claim_ids = {cell(r, "claim_id") for r in ledger(self.led / "claims.csv") if cell(r, "claim_id")}
        pids = self._all_pids()
        text = "\n".join(self.raw.values())
        used = set(cites_of(text))
        for key in sorted(used - set(keys)):
            self.add("R-CITE-01", "manuscript", f"citation '{key}' used but absent from citations.csv", "register it")
        for key, row in keys.items():
            if cell(row, "used_in") == "":
                self.add("R-CITE-02", key, "citation never used (used_in empty)", "remove or cite it")
            for pid in pids_of(cell(row, "used_in")):
                if pid not in pids:
                    self.add("R-LEDGER-02", key, f"used_in references missing paragraph {pid}")
                elif pid in self._pid_texts() and key not in cites_of(self._pid_texts()[pid]):
                    self.add("R-LEDGER-02", key,
                             f"used_in {pid} but no \\cite{{{key}}} in that paragraph")
            for cid in split_list(cell(row, "supports_claims")):
                if claims_exist and cid not in claim_ids:
                    self.add("R-LEDGER-02", key, f"supports_claims references unknown claim {cid}")
            if not split_list(cell(row, "supports_claims")):
                self.add("R-CITE-03", key, "citation not bound to any claim", "bind supports_claims")
            if cell(row, "verified").lower() == "yes" and not cell(row, "doi"):
                self.add("R-CITE-03", key, "verified=yes but no DOI/URL", "add DOI or set verified=no")
            if cell(row, "verified").lower() in {"no", "unchecked"}:
                self.add("R-CITE-02", key, "citation not verified", "verify DOI/title/year")

    def _all_pids(self) -> set[str]:
        return {p.pid for paras in self.paras.values() for p in paras}

    def check_numbers(self) -> None:
        rows = ledger(self.led / "numbers.csv")
        pairs: set[tuple[float, str]] = set()
        units_by_value: dict[float, set[str]] = {}
        for row in rows:
            value = to_float(cell(row, "value"))
            if value is None:
                continue
            unit = cell(row, "unit").strip().lower()
            unit = canon_unit(unit)
            pairs.add((value, unit))
            units_by_value.setdefault(value, set()).add(unit)
        for lang in ("en", "zh"):
            if lang not in self.paras:
                continue
            for para in self.paras[lang]:
                for value, unit, ctx in numbers_in(para.text):
                    canon = canon_unit(unit)
                    if (value, canon) in pairs:
                        continue
                    if value in {90.0, 95.0, 99.0} and STAT_CONST.search(ctx):
                        continue
                    if value in {0.05, 0.01, 0.001} and re.search(r"\bp\b", ctx, re.IGNORECASE):
                        continue
                    ledger_units = {u for u in units_by_value.get(value, set()) if u}
                    if ledger_units and canon not in ledger_units:
                        self.add("R-NUM-02", para.pid,
                                 f"number {value:g} uses unit '{canon}' but ledger has "
                                 f"{sorted(ledger_units)}",
                                 "fix the unit or the ledger")
                        continue
                    self.add("R-NUM-01", para.pid,
                             f"number {value:g}{unit} not registered in numbers.csv",
                             "register it or fix the text")
        for row in rows:
            nid = cell(row, "number_id")
            if not cell(row, "definition_source"):
                self.add("R-LEDGER-02", nid, "empty definition_source, number is untraceable",
                         "point to the data file/table/script")
            value = to_float(cell(row, "value"))
            for pid in pids_of(cell(row, "used_in")):
                if pid not in self._all_pids():
                    self.add("R-NUM-03", nid, f"used_in references missing paragraph {pid}")
                elif value is not None and pid in self._pid_texts():
                    text_pid = self._pid_texts()[pid]
                    found = {v for v, _, _ in numbers_in(text_pid)}
                    found |= {float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", text_pid)}
                    if value not in found:
                        self.add("R-LEDGER-02", nid,
                                 f"used_in {pid} but {value:g} does not appear there")

    def check_glossary(self) -> None:
        rows = ledger(self.led / "glossary.csv")
        pids = self._all_pids()
        texts = [p.text for paras in self.paras.values() for p in paras]
        for row in rows:
            term = cell(row, "term_en")
            first_use = cell(row, "first_use")
            if first_use and first_use not in pids:
                self.add("R-LEDGER-02", term, f"first_use references missing paragraph {first_use}")
            for variant in split_list(cell(row, "forbidden_variants")):
                for text in texts:
                    if re.search(r"[\u4e00-\u9fff]", variant):
                        hit = variant in text
                    else:
                        hit = bool(re.search(
                            rf"(?<![A-Za-z0-9_]){re.escape(variant)}(?![A-Za-z0-9_])",
                            text, re.IGNORECASE))
                    if hit:
                        self.add("R-TERM-01", "manuscript",
                                 f"forbidden term variant '{variant}' used (prefer '{term}')",
                                 "replace with glossary term")
                        break

    # ---------- L2: structure / prose ----------
    def load_outline(self) -> None:
        if not self.outline_path.exists():
            return
        text = self.outline_path.read_text(encoding="utf-8-sig", errors="replace")
        for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.MULTILINE):
            start, end = m.end(), text.find("\n## ", m.end())
            block = text[start:end if end != -1 else len(text)]
            entry = {"heading": m.group(1).strip(), "budget": None, "reader_question": ""}
            b = re.search(r"word_budget\s*[:：]\s*(\d+)", block)
            if b:
                entry["budget"] = int(b.group(1))
            q = re.search(r"reader_question\s*[:：]\s*(.+)", block)
            if q:
                entry["reader_question"] = q.group(1).strip()
            self.outline.append(entry)

    def check_structure(self) -> None:
        text = self.raw.get("en", "") or self.raw.get("zh", "")
        if not text:
            return
        if not self.outline:
            if self.allow_partial:
                self.add("R-STRUCT-01", "outline", "no outline; structure comparison skipped",
                         severity="minor")
            return
        known = {"abstract", "introduction", "method", "results", "discussion", "conclusion",
                 "related work", "experiments", "background", "ablation study",
                 "acknowledgment", "acknowledgements", "references", "appendix"}
        ordered: list[tuple[str, str]] = []
        for name, body in sections(text):
            norm = norm_heading(name)
            if norm:
                ordered.append((norm, body))
        out_sections = {norm_heading(e["heading"]) for e in self.outline}
        out_sections.discard("")
        for name in sorted(out_sections - {n for n, _ in ordered}):
            self.add("R-STRUCT-01", name, "outline section missing from manuscript")
        for idx, (name, body) in enumerate(ordered):
            if name in out_sections:
                continue
            # 只豁免真正的文档标题：文档第一段、无 P-ID、正文极短
            if idx == 0 and not P_ID_RE.search(body) and word_count(body) < 30:
                continue
            self.add("R-STRUCT-01", name, "manuscript section missing from outline")
        for entry in self.outline:
            if not entry["reader_question"]:
                self.add("R-STRUCT-01", entry["heading"], "outline entry has no reader_question",
                         "state the reader question it answers")

    def check_pids(self) -> None:
        for lang, paras in self.paras.items():
            seen = set()
            for p in paras:
                if p.pid in seen:
                    self.add("R-LEDGER-01", p.pid, f"duplicate P-ID in {lang}")
                seen.add(p.pid)
        text = self.raw.get("en", "") or self.raw.get("zh", "")
        if text and not P_ID_RE.search(text):
            self.add("R-STRUCT-03", "manuscript", "no P-ID anchors found", "add % [P-001] markers")
        for name, body in sections(text):
            norm = norm_heading(name)
            if not norm or not body.strip():
                continue
            if norm in {"references", "acknowledgment", "acknowledgements", "funding",
                        "conflict of interest", "data availability", "author contributions",
                        "supplementary"}:
                continue
            if not P_ID_RE.search(body):
                self.add("R-STRUCT-03", name,
                         "section has no P-ID anchors; its numbers/citations escape checks",
                         "add % [P-###] before each paragraph")

    def check_prose(self) -> None:
        terms: set[str] = set()
        for row in ledger(self.led / "glossary.csv"):
            for key in ("term_en", "term_cn"):
                value = cell(row, key)
                if value:
                    terms.add(value.lower())
        for lang in ("en", "zh"):
            text = self.raw.get(lang, "")
            if not text:
                continue
            secs = sections(text)
            abstract = next((body for name, body in secs
                             if norm_heading(name) == "abstract" or "摘要" in name), "")
            if abstract:
                first = sentences(re.sub(r"%?\s*\[P-\d{3}\]", " ", abstract))
                if first and FILLER_OPEN.search(first[0].strip()):
                    self.add("R-PROSE-01", "abstract", "abstract opens with generic filler",
                             "replace with a target sentence naming the specific gap")
            for name, body in secs:
                self._check_section_prose(name, body, lang, terms)
            self._check_lists(text)
            self._check_duplicates(text)

    def _check_section_prose(self, name: str, body: str, lang: str, terms: set[str]) -> None:
        norm = norm_heading(name)
        argumentative = norm in {"abstract", "introduction", "discussion", "conclusion"}
        for p in paragraphs(body):
            sents = sentences(p.text)
            run = 0
            for s in sents:
                low = s.lower()
                informative = bool(
                    re.search(r"\d", s) or CITE_TEX_RE.search(s) or CITE_MD_RE.search(s)
                    or re.search(r"(Fig\.|Table|\\ref\{|\\eqref\{|\\autoref\{)", s)
                    or any(t in low for t in terms))
                run = 0 if informative else run + 1
                if argumentative and run >= 3:
                    self.add("R-PROSE-02", p.pid, "3+ consecutive sentences without concrete content",
                             "delete or add evidence/numbers")
                    break
            for s in sents:
                hit = BARE_ADJ.search(s)
                cn_hit = CN_BARE_ADJ.search(s)
                if (hit or cn_hit) and not TECH_COLLOC.search(s) and not CN_TECH.search(s) \
                        and not re.search(r"\d|Figure|Fig\.|Table|\[@|\\cite[a-zA-Z]*|\\ref", s):
                    token = hit.group(0) if hit else cn_hit.group(0)
                    self.add("R-PROSE-04", p.pid, f"unsupported adjectival claim: '{token}'",
                             "delete the adjective or add a comparison")
        if lang == "en":
            for entry in self.outline:
                if norm_heading(entry["heading"]) == norm and entry["budget"]:
                    budget = entry["budget"]
                    if norm == "abstract":
                        budget = max(budget, 180)
                    actual = word_count(body)
                    if actual > budget * 1.2:
                        self.add("R-PROSE-05", name,
                                 f"section ~{actual} words exceeds budget {budget} by >20%",
                                 "cut, do not expand other sections")

    def _check_lists(self, text: str) -> None:
        run = 0
        items: list[str] = []
        recent: list[str] = []
        for line in text.splitlines():
            if LIST_LINE.match(line):
                run += 1
                items.append(line)
                if run == 4:
                    avg = sum(len(re.findall(r"[A-Za-z\u4e00-\u9fff]+", it)) for it in items) / 4
                    if avg <= 5 and not any("contribution" in x.lower() for x in recent[-3:]):
                        self.add("R-PROSE-03", "manuscript",
                                 "4+ short list fragments without progression",
                                 "merge or convert to argument")
            else:
                run = 0
                items = []
                if line.strip():
                    recent.append(line.strip())
                    recent = recent[-3:]

    def _check_duplicates(self, text: str) -> None:
        norm = []
        for name, body in sections(text):
            for s in sentences(body):
                s = re.sub(r"%?\s*\[P-\d{3}\]", " ", s)
                if BOILERPLATE.search(s):
                    continue
                toks = set(re.findall(r"[a-z0-9]+", s.lower()))
                if len(toks) >= 10:
                    norm.append((name, toks))
        for i in range(len(norm)):
            for j in range(i + 1, len(norm)):
                a, b = norm[i][1], norm[j][1]
                inter = len(a & b) / max(1, len(a | b))
                if inter >= 0.92:
                    self.add("R-HACK-02", "manuscript", "near-duplicate sentences across sections",
                             "keep one instance")

    def check_bilingual(self) -> None:
        if "en" not in self.paras or "zh" not in self.paras:
            return
        en = {p.pid: p.text for p in self.paras["en"]}
        zh = {p.pid: p.text for p in self.paras["zh"]}
        for pid in sorted(set(en) - set(zh)):
            self.add("R-BILING-01", pid, "P-ID present in EN but missing in ZH")
        for pid in sorted(set(zh) - set(en)):
            self.add("R-BILING-01", pid, "P-ID present in ZH but missing in EN")
        for pid in sorted(set(en) & set(zh)):
            en_pairs = {(v, canon_unit(u)) for v, u, _ in numbers_in(en[pid])}
            zh_pairs = {(v, canon_unit(u)) for v, u, _ in numbers_in(zh[pid])}
            for v, u in sorted(en_pairs - zh_pairs):
                self.add("R-BILING-02", pid, f"value {v:g} [{u}] appears in EN but not in ZH")
            for v, u in sorted(zh_pairs - en_pairs):
                self.add("R-BILING-02", pid, f"value {v:g} [{u}] appears in ZH but not in EN")

    def check_workflow(self) -> None:
        """P4/P6 gate: required artifacts exist and findings.jsonl is well formed."""
        for name in ("intake.md", "plan.md", "outline.md", "findings.jsonl", "decision_log.md"):
            if not (self.project / name).exists():
                self.add("R-GATE-01", name, f"required workflow artifact missing: {name}",
                         "produce it before claiming the gate passed")
        findings_path = self.project / "findings.jsonl"
        seen_ids: set = set()
        if findings_path.exists():
            for i, line in enumerate(findings_path.read_text(encoding="utf-8-sig").splitlines(), 1):
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "line is not valid JSON")
                    continue
                if not isinstance(obj, dict):
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "finding is not a JSON object")
                    continue
                missing = GATE_FIELDS - set(obj)
                if missing:
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"missing fields: {sorted(missing)}")
                fid = obj.get("finding_id")
                if fid in seen_ids:
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"duplicate finding_id {fid}")
                seen_ids.add(fid)
                if obj.get("severity") not in {"blocker", "major", "minor"}:
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "invalid severity")
                dim = obj.get("dimension")
                if dim not in {None, "", "null", "n/a"} and not re.fullmatch(r"A[1-9]", str(dim)):
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"invalid dimension '{dim}'")
                rule = str(obj.get("rule") or "")
                if not re.fullmatch(r"R-[A-Z]+-\d{2}", rule):
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"invalid rule id '{rule}'")
                locus = str(obj.get("locus") or "")
                if not (re.fullmatch(r"P-\d{3}", locus)
                        or re.fullmatch(r"[\w./\-]+:\d+", locus)
                        or locus in {"project", "manuscript", "tex", "numbers", "abstract"}):
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"invalid or unverifiable locus '{locus}'")
                elif re.fullmatch(r"P-\d{3}", locus) and locus not in self._all_pids():
                    self.add("R-GATE-01", f"findings.jsonl:{i}", f"locus {locus} does not exist")
                if not str(obj.get("fix") or "").strip():
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "empty fix")
                if not str(obj.get("disproof") or "").strip():
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "empty disproof")
                if obj.get("source") not in {"critic", "script", "human"}:
                    self.add("R-GATE-01", f"findings.jsonl:{i}", "invalid source")
        log_path = self.project / "decision_log.md"
        if log_path.exists():
            text = log_path.read_text(encoding="utf-8-sig", errors="replace")
            match = re.search(r"independence\s*[:：]\s*(high|medium|degraded|none)", text)
            if not match:
                self.add("R-GATE-02", "decision_log.md", "no independence record")
            elif match.group(1) == "none":
                self.add("R-GATE-01", "decision_log.md", "independence=none cannot pass P4")
            elif match.group(1) == "degraded":
                self.add("R-GATE-02", "decision_log.md",
                         "independence=degraded requires a waiver and human spot-check",
                         severity="minor")

    # ---------- run ----------
    def run(self) -> list[Finding]:
        self.check_structure_files()
        self.load_manuscripts()
        self.load_outline()
        self.check_tex_artifacts()

        def have(name: str) -> bool:
            return (self.led / name).exists()

        if not self.allow_partial or have("claims.csv"):
            self.check_claims()
        if not self.allow_partial or have("citations.csv"):
            self.check_citations()
        if not self.allow_partial or have("numbers.csv"):
            self.check_numbers()
        if not self.allow_partial or have("glossary.csv"):
            self.check_glossary()
        self.check_structure()
        self.check_pids()
        self.check_prose()
        self.check_bilingual()
        if self.gate:
            self.check_workflow()
        return self.findings


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="L0-L2 checks for sci-paper-authoring projects")
    ap.add_argument("--project", required=True, type=Path)
    ap.add_argument("--strict", action="store_true", help="any finding fails")
    ap.add_argument("--allow-partial", action="store_true",
                    help="missing ledgers/outline become non-blocking (light mode)")
    ap.add_argument("--gate", action="store_true",
                    help="also validate P4/P6 workflow artifacts (findings.jsonl, decision_log.md)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of text")
    args = ap.parse_args()

    project = args.project.resolve()
    checker = Checker(project, allow_partial=args.allow_partial, gate=args.gate)
    findings = checker.run()
    counts = count_by_severity(findings)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    report = write_report(project, findings, {"stamp": stamp, "project": str(project),
                                              "strict": args.strict,
                                              "allow_partial": args.allow_partial,
                                              "gate": args.gate,
                                              "counts": counts})

    if args.json:
        payload = {"counts": counts, "report": str(report),
                   "findings": [f.to_dict() for f in findings]}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        for f in findings:
            print(f"[{f.severity.upper():7}] {f.rule} {f.locus}: {f.message}")
            if f.fix:
                print(f"          fix: {f.fix}")
        print(f"\nSummary: blocker={counts['blocker']} major={counts['major']} minor={counts['minor']}")
        print(f"Report:  {report}")

    if counts["blocker"] or (args.strict and counts["major"]):
        return 2
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
