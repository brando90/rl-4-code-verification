"""TLDR: Verify every '% SRC: <repo path> :: <needle>' comment in main.tex against the repo; write qa/source_check.md with resolved file#line links.
usage: python scripts/check_sources.py <repo_root>   (exit 1 if any needle is missing)
"""
import re, sys
from pathlib import Path
here = Path(__file__).resolve().parent.parent
repo = Path(sys.argv[1])
rows, bad = [], 0
for n, line in enumerate((here / "main.tex").read_text().splitlines(), 1):
    m = re.match(r"\s*% SRC: (\S+) :: (.+?)\s*$", line)
    if not m: continue
    path, needle = m.groups(); f = repo / path
    hit = None
    if f.exists():
        for k, l in enumerate(f.read_text(errors="replace").splitlines(), 1):
            if needle in l: hit = k; break
    ok = hit is not None; bad += not ok
    rows.append(f"| main.tex:{n} | `{path}#L{hit}` | {'OK' if ok else '**MISSING**'} | {needle[:90].replace('|', '/')} |")
out = here / "qa" / "source_check.md"; out.parent.mkdir(exist_ok=True)
out.write_text("# Source check: every number in main.tex against the repo\n\n"
               f"{len(rows)} SRC comments, {len(rows) - bad} found, {bad} missing.\n\n| tex line | source | status | needle |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")
print(f"{len(rows)} SRC comments, {bad} missing -> {out}")
sys.exit(1 if bad else 0)
