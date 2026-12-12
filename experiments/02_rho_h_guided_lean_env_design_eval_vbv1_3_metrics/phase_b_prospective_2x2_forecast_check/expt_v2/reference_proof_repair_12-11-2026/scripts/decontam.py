#!/usr/bin/env python3
"""AT-3834 decontamination screen: repaired proof text vs the protected VeriBench corpus (rl4cv.screens, exact + word-5-gram Jaccard>=0.7)."""
import json, re, sys
from pathlib import Path
sys.path.insert(0, '/lfs/skampere1/0/brando9/at3827/repo/src'); sys.path.insert(0, '/lfs/skampere1/0/brando9/at3834')
from rl4cv.screens import screen, shingles, jaccard
from collections import defaultdict
W = Path('/lfs/skampere1/0/brando9/at3834'); root = Path('/lfs/skampere1/0/brando9/veribench/veribench_dataset')
files = [p for p in (root / 'py_src').rglob('*.py') if '__pycache__' not in p.parts]
files += [p for p in (root / 'lean_src').rglob('*.lean') if '.lake' not in p.parts and 'lean-playground' not in p.parts]
protected = {str(p.relative_to(root)): p.read_text(encoding='utf-8', errors='replace') for p in sorted(files)}
assert protected, 'empty protected corpus'
def body(src):
    out = []
    for m in re.finditer(r'-- !benchmark @start (proof|proof_aux)[^\n]*\n(.*?)-- !benchmark @end \1', src, re.S): out.append(m.group(2))
    return '\n'.join(out)
tasks = sorted(p.name for p in (W / 'work').glob('verina_*'))
pool_body = {t: body((W / 'work' / t / 'task.lean').read_text()) for t in tasks}
pool_file = {t: (W / 'work' / t / 'task.lean').read_text() for t in tasks}
orig_file = {t: (W / 'orig' / t / 'task.lean').read_text() for t in tasks}
res = {}
for name, pool in (('repaired_proof_bodies', pool_body), ('repaired_whole_files', pool_file), ('original_whole_files', orig_file)):
    rep = screen(pool, protected)
    res[name] = {k: (v if not isinstance(v, (set, frozenset)) else sorted(v)) for k, v in rep.items() if k != 'hits'}
    res[name]['hits'] = [{'id': h.item_id if hasattr(h, 'item_id') else h['item_id'], 'exact': (h.exact_match if hasattr(h, 'exact_match') else h.get('exact_match')), 'max_jaccard': round(h.max_jaccard if hasattr(h, 'max_jaccard') else h['max_jaccard'], 4), 'nearest': (h.nearest if hasattr(h, 'nearest') else h.get('nearest'))} for h in (rep['hits'] if 'hits' in rep else [])]
psh = {k: shingles(v) for k, v in protected.items()}
idx = defaultdict(list)
for k, sh in psh.items():
    for x in sh: idx[x].append(k)
mx = {}
for t, txt in pool_body.items():
    sh = shingles(txt); cands = {k for x in sh for k in idx.get(x, ())}
    best = max(((jaccard(sh, psh[k]), k) for k in cands), default=(0.0, None)); mx[t] = [round(best[0], 4), best[1]]
res['max_jaccard_repaired_proof_body_per_task'] = mx
res['protected_files'] = len(protected)
Path(W / 'receipts_final').mkdir(exist_ok=True)
(W / 'receipts_final' / 'decontamination.json').write_text(json.dumps(res, indent=1, default=str))
for n in ('repaired_proof_bodies', 'repaired_whole_files', 'original_whole_files'):
    r = res[n]; print(n, {k: v for k, v in r.items() if k != 'hits' and not isinstance(v, list)}, 'max_j', max((h['max_jaccard'] for h in r['hits']), default=None), 'exact', [h['id'] for h in r['hits'] if h['exact']])
