"""TLDR: Verify every '% SRC: <repo path> :: <needle>' comment across all ICML 2027 TeX sources against the repo; write qa/source_check.md (exit 1 if any needle is missing)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent.parent
repo = Path(sys.argv[1]).resolve()
tex_files = [here / "00_main_icml2027.tex", here / "00_main_arxiv.tex", here / "body.tex"] + sorted((here / "sections").glob("*.tex"))

rows: list[str] = []
bad = 0
for tf in tex_files:
    if not tf.exists():
        continue
    rel_tf = tf.relative_to(here)
    for lineno, line in enumerate(tf.read_text(encoding="utf-8").splitlines(), 1):
        m = re.match(r"\s*% SRC: (\S+) :: (.+?)\s*$", line)
        if not m:
            continue
        path, needle = m.groups()
        f = repo / path
        hit = None
        if f.exists():
            for k, src_line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                if needle in src_line:
                    hit = k
                    break
        ok = hit is not None
        if not ok:
            bad += 1
        rows.append(f"| `{rel_tf}:{lineno}` | `{path}#L{hit}` | {'OK' if ok else '**MISSING**'} | `{needle[:85].replace('|', '/')}` |")

out = here / "qa" / "source_check.md"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(
    "# ICML 2027 Source Check: Every `% SRC:` Comment Verified Against the Repo\n\n"
    f"{len(rows)} SRC comments, {len(rows) - bad} found, {bad} missing.\n\n"
    "| TeX location | Source | Status | Needle |\n|---|---|---|---|\n"
    + "\n".join(rows) + "\n",
    encoding="utf-8",
)
print(f"{len(rows)} SRC comments, {bad} missing -> {out}")
sys.exit(1 if bad else 0)
