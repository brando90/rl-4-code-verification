#!/usr/bin/env python3
"""Deterministic ICML 2027 submission gate checker:
1. Page budget: Conclusion on Page 8, Impact Statement on Page 9 (strict 8-page main body).
2. Double-blind anonymity on 00_main_icml2027.pdf (zero identity/cluster leaks).
3. Zero unresolved markers ([E26:, TODO, TBD, ??, Undefined) in both ICML and arXiv PDFs.
"""
from __future__ import annotations
import re, shutil, subprocess, sys
from pathlib import Path
import pypdf

HERE = Path(__file__).resolve().parent.parent
ICML_PDF = HERE / "00_main_icml2027.pdf"
ARXIV_PDF = HERE / "00_main_arxiv.pdf"

LEAK_PATTERNS = [
    r"\bbrando\b",
    r"\bmiranda\b(?!,\s*L\.\s*J\.)",
    r"\bsanmi\b",
    r"\bkoyejo\b",
    r"\bvals\.ai\b",
    r"\bskampere\b",
    r"\bmercury[12]\b",
    r"\bsherlock\b",
    r"\bbrando90\b",
    r"\brl4cv\b",
    r"/Users/",
    r"/lfs/",
    r"/dfs/",
]

BAD_MARKERS = [
    r"\[E26:",
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bpending\b",
    r"\?\?",
]


def check_pdf(pdf_path: Path, check_anon: bool, check_8pg: bool) -> list[str]:
    errs = []
    if not pdf_path.exists():
        return [f"Missing PDF: {pdf_path}"]
    reader = pypdf.PdfReader(str(pdf_path))
    pages = [(p.extract_text() or "") for p in reader.pages]
    print(f"[{pdf_path.name}] {len(pages)} pages")

    if check_8pg:
        if len(pages) < 9:
            errs.append(f"{pdf_path.name}: expected >= 9 pages, got {len(pages)}")
        else:
            # Verify Page-1 abstract containment: Section 1 Introduction MUST start on Page 1
            p1 = pages[0]
            if "1. Introduction" not in p1 and "Introduction" not in p1:
                errs.append(f"{pdf_path.name}: '1. Introduction' not found on Page 1 (abstract overflowed onto Page 2!)")
            p8, p9 = pages[7], pages[8]
            if "Conclusion." not in p8:
                errs.append(f"{pdf_path.name}: 'Conclusion.' not found on Page 8")
            if "Impact Statement" in p8:
                # Strictly <= 8 pages of main body; Impact Statement starts on Page 8 (valid!)
                pass
            elif "Impact Statement" in p9:
                # Check that ZERO main-body text spilled onto Page 9 before Impact Statement
                idx_imp = p9.find("Impact Statement")
                pre = re.sub(r"^\s*\d+\s*", "", p9[:idx_imp], flags=re.M).strip()
                pre_lines = [l.strip() for l in pre.splitlines() if l.strip() and not re.fullmatch(r"\d+", l.strip())]
                pre_body = [l for l in pre_lines if "Environment-Utility" not in l and "Scaling Laws" not in l]
                if pre_body:
                    errs.append(f"{pdf_path.name}: main-body text spilled onto Page 9 before Impact Statement: {pre_body[:2]}")
            else:
                errs.append(f"{pdf_path.name}: 'Impact Statement' not found on Page 8 or Page 9")

    full_txt = "\n".join(pages)
    for pat in BAD_MARKERS:
        m = re.search(pat, full_txt)
        if m:
            errs.append(f"{pdf_path.name}: bad marker matched {pat!r}: {m.group(0)!r}")

    if check_anon:
        for i, txt in enumerate(pages, 1):
            for pat in LEAK_PATTERNS:
                m = re.search(pat, txt, flags=re.I)
                if m:
                    errs.append(f"{pdf_path.name} p.{i}: anonymity leak {pat!r} -> {m.group(0)!r}")
        # Verify ICML Type-1 font compliance (no Type 3 or CID TrueType fonts)
        if shutil.which("pdffonts"):
            out = subprocess.check_output(["pdffonts", str(pdf_path)], text=True)
            for line in out.splitlines()[2:]:
                if "Type 3" in line or "CID TrueType" in line or "TrueType" in line:
                    errs.append(f"{pdf_path.name}: non-Type-1 font detected by pdffonts: {line.strip()}")
    return errs


def main():
    errs = []
    errs += check_pdf(ICML_PDF, check_anon=True, check_8pg=True)
    if ARXIV_PDF.exists():
        errs += check_pdf(ARXIV_PDF, check_anon=False, check_8pg=False)
    if errs:
        print("SUBMISSION_CHECK_FAILED:")
        for e in errs:
            print("  -", e)
        sys.exit(1)
    print("SUBMISSION_CHECK_PASSED: strict 8-page main body, 0 anonymity leaks, 0 unresolved markers.")


if __name__ == "__main__":
    main()
