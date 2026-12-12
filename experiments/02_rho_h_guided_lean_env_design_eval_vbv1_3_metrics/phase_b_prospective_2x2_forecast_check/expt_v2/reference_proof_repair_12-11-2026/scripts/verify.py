#!/usr/bin/env python3
"""Verify one repaired VERINA task.lean (AT-3834). Usage: verify.py TASK [--dir work] [--out receipt.json]
Checks: frozen regions equal to orig; no forbidden tokens; Lean 4.22.0 compile exit 0 without errors; kernel axioms honest
(kernel_axioms_pinned.py); non-vacuity examples from test.json (precond holds, expected postcond holds, unexpected fails)."""
import argparse, json, re, subprocess, os, sys, hashlib, tempfile
W = '/lfs/skampere1/0/brando9/at3834'
L = '/lfs/skampere1/0/brando9/rl4cv_e01/rl-4-code-verification/external/veribench_scorer/veribench_dataset/lean_src'
ENV = dict(os.environ, PATH='/lfs/skampere1/0/brando9/.elan/bin:' + os.environ['PATH'])
OPEN = re.compile(r'^[ \t]*-- !benchmark @start (\w+)', re.M)
def regions(src):
    """split source into (frozen text, {section: body}) where editable sections are proof and proof_aux."""
    editable = {'proof', 'proof_aux'}
    out, secs, pos = [], {}, 0
    for m in re.finditer(r'-- !benchmark @start (\w+)[^\n]*\n(.*?)-- !benchmark @end \1', src, re.S):
        name = m.group(1)
        if name in editable:
            out.append(src[pos:m.start(2)]); secs[name] = m.group(2); pos = m.end(2)
    out.append(src[pos:])
    return '\x00'.join(out), secs
def run(cmd, timeout=600, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=ENV, cwd=cwd)
    return p.returncode, p.stdout + p.stderr
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('task'); ap.add_argument('--dir', default='work'); ap.add_argument('--out')
    a = ap.parse_args()
    t = a.task; new_p = f'{W}/{a.dir}/{t}/task.lean'; old_p = f'{W}/orig/{t}/task.lean'
    new, old = open(new_p).read(), open(old_p).read()
    r = {'task': t, 'task_lean_sha256': hashlib.sha256(new.encode()).hexdigest(), 'orig_sha256': hashlib.sha256(old.encode()).hexdigest()}
    fn, sn = regions(new); fo, so = regions(old)
    r['frozen_regions_identical'] = (fn == fo)
    body = re.sub(r'--[^\n]*', '', new)  # line comments
    forb = [w for w in ('sorry', 'admit', 'native_decide', 'axiom ', 'ofReduceBool', 'implemented_by', 'extern', 'unsafe', 'partial def', 'opaque', 'decide +kernel', 'decide (config', 'set_option maxHeartbeats 0') if re.search(r'(?<![\w.])' + re.escape(w.strip()) + (r'(?![\w])' if w.endswith(' ') is False else r'\b'), body)]
    r['forbidden_tokens_found'] = forb
    rc, out = run(['lake', 'env', 'lean', new_p], cwd=L)
    errs = [l for l in out.splitlines() if ': error:' in l]
    r['compile'] = {'rc': rc, 'errors': errs[:5], 'sorry_warning': 'declaration uses' in out and 'sorry' in out}
    rc2, out2 = run(['python3', f'{W}/kernel_axioms_pinned.py', new_p, '--lake-dir', L, '--timeout', '600'])
    try:
        k = json.loads(out2[out2.index('{'):out2.rindex('}') + 1])
        r['kernel'] = {k_: k[k_] for k_ in ('probe_ok', 'n_stated', 'n_honest', 'n_sorry_ax', 'n_native_decide', 'n_declared_axiom', 'n_unknown', 'ic_pp')}
        r['kernel']['theorems'] = [(x['name'], x['axioms'], x['category']) for x in k['theorems']]
    except Exception as e:
        r['kernel'] = {'error': str(e), 'tail': out2[-400:]}
    # non-vacuity examples
    td = f'{W}/orig/{t}'; task = json.load(open(td + '/task.json')); tests = json.load(open(td + '/test.json'))
    name = task['signature']['name']; params = [p['param_name'] for p in task['signature']['parameters']]
    nv = []
    pre = f'{name}_precond'; post = f'{name}_postcond'
    def lit(x):
        return json.dumps(x) if isinstance(x, (bool, int)) is False and not isinstance(x, str) else (str(x).lower() if isinstance(x, bool) else str(x))
    def lean_lit(x):
        if isinstance(x, bool): return 'true' if x else 'false'
        if isinstance(x, str): return x if not x.startswith('"') and ('#[' in x or '[' in x or x.lstrip('-').isdigit()) else json.dumps(x) if False else x
        return json.dumps(x)
    ex_lines = ['', '-- AT-3834 non-vacuity probes (appended by verify.py, not part of the receipt file)']
    ptypes = {p['param_name']: p['param_type'] for p in task['signature']['parameters']}
    rtype = task['signature']['return_type']
    def val(x, typ):
        if typ.strip() == 'String': return json.dumps(x, ensure_ascii=False)
        if isinstance(x, bool): return 'true' if x else 'false'
        if isinstance(x, (int, float)): return str(x)
        return str(x)
    base = len(new.splitlines()) + 1
    probes = []  # (kind, line)
    def add(kind, text):
        ex_lines.append(text); probes.append((kind, base + len(ex_lines) - 1))
    has_h = bool(re.search(r'def ' + re.escape(post) + r'\b[^\n]*h_precond', old))
    hb = f'(h : {pre} ARGS) : ' if False else ''
    tac = f'first | decide | simp | (unfold {post}; first | decide | simp) | (unfold {pre}; first | decide | simp)'
    for tc in tests[:5]:
        args = ' '.join('(' + val(tc['input'][p], ptypes[p]) + ')' for p in params)
        e = val(tc['expected'], rtype)
        add('pre', f'example : {pre} {args} := by first | decide | simp | trivial')
        add('exp', (f'example (h : {pre} {args}) : {post} {args} ({e}) h := by {tac}') if has_h else f'example : {post} {args} ({e}) := by {tac}')
        for u in tc.get('unexpected', [])[:2]:
            add('unexp', (f'example (h : {pre} {args}) : ¬ {post} {args} ({val(u, rtype)}) h := by {tac}') if has_h else f'example : ¬ {post} {args} ({val(u, rtype)}) := by {tac}')
    nvsrc = new + '\n'.join(ex_lines) + '\n'
    with tempfile.NamedTemporaryFile('w', suffix='.lean', dir=f'{W}/tmp', delete=False) as f:
        f.write(nvsrc); nvp = f.name
    rc3, out3 = run(['lake', 'env', 'lean', nvp], cwd=L)
    bad = set()
    for l in out3.splitlines():
        m = re.search(r':(\d+):\d+: error', l)
        if m: bad.add(int(m.group(1)))
    # an example spans one line; errors point at its line (or just after for multi-line goals)
    cnt = {'pre': [0, 0], 'exp': [0, 0], 'unexp': [0, 0]}
    for kind, ln in probes:
        cnt[kind][1] += 1
        if ln not in bad: cnt[kind][0] += 1
    r['nonvacuity'] = {'precond_satisfied': cnt['pre'], 'expected_postcond_holds': cnt['exp'], 'unexpected_postcond_refuted': cnt['unexp'], 'rc': rc3}
    os.unlink(nvp)
    nv_ok = cnt['pre'][0] >= 1 and (cnt['exp'][0] + cnt['unexp'][0]) >= 1
    r['nonvacuity']['ok'] = nv_ok
    r['PASS'] = bool(r['frozen_regions_identical'] and not forb and rc == 0 and not errs and r['kernel'].get('n_honest') == r['kernel'].get('n_stated') and r['kernel'].get('n_stated', 0) >= 1 and r['kernel'].get('probe_ok') and nv_ok)
    s = json.dumps(r, indent=1)
    if a.out: open(a.out, 'w').write(s)
    print(s)
main()
