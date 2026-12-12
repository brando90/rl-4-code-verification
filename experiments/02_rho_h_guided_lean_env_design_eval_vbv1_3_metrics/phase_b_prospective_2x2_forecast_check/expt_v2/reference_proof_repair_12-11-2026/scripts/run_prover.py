#!/usr/bin/env python3
"""AT-3834 prover driver: Codex gpt-6-astra repairs one VERINA reference proof per task, verified by verify.py, up to 3 rounds."""
import json, os, subprocess, sys, time, concurrent.futures as cf
W = '/lfs/skampere1/0/brando9/at3834'
L = '/lfs/skampere1/0/brando9/rl4cv_e01/rl-4-code-verification/external/veribench_scorer/veribench_dataset/lean_src'
HOME = '/lfs/skampere1/0/brando9'
LANES = {
 'vals-codex': (['python3', f'{HOME}/.local/bin/vals-codex', '--', 'codex'], f'{HOME}/.codex-vals-skampere1'),
 'stanford-claude': None,
}
TASKS = sys.argv[1].split(',')
EFFORT = sys.argv[2] if len(sys.argv) > 2 else 'high'
TIMEOUT = 45 * 60
PROMPT = """You are repairing ONE frozen VERINA reference proof in Lean 4.22.0 (core Lean, no Mathlib import unless the file already has one; check with the compiler).

File to edit (the only file you may change): {path}
Original (read-only) copy: {orig}

Task: the theorem `*_spec_satisfied` must be fully proved. Current state: {state}

Hard rules:
1. Edit ONLY the text between `-- !benchmark @start proof` ... `@end proof` and between `@start proof_aux` ... `@end proof_aux` (helper lemmas go in proof_aux, which sits before the theorem). Every other byte of the file (precond, code, postcond, aux sections, theorem statement) must stay identical. A mechanical check compares them.
2. Forbidden anywhere: sorry, admit, native_decide, `axiom`, ofReduceBool, implemented_by, unsafe, partial, opaque, decide +kernel, maxHeartbeats 0. Every named theorem/lemma must depend only on propext, Classical.choice, Quot.sound.
3. If the specification really cannot be proved because the code is wrong or the spec is false, do NOT weaken anything: write the single line `SPEC_PROBLEM: <reason>` to {path}.problem and stop. Otherwise prove it.
4. Verify with: cd {lake} && PATH={elan}:$PATH lake env lean {path}   (must print no `error`, and no `declaration uses sorry`). Compile takes seconds; iterate.
5. Then run: python3 {w}/verify.py {task}   and make it print "PASS": true (it checks frozen regions, forbidden tokens, compile, kernel axioms, and non-vacuity probes from test.json).
6. No network, no other files, no git. Keep proofs robust (avoid fragile simp sets that depend on the exact goal display).

When done reply with one line: the task id, PASS or FAIL, and the number of lines of your proof.
"""
def run_claude(prompt, logf):
    cmd = [f'{HOME}/.local/bin/claude-stanford-guarded', '-p', '--permission-mode', 'bypassPermissions', '--model', 'claude-opus-5-5', '--max-turns', '150', '--output-format', 'stream-json', '--verbose']
    env = dict(os.environ, PATH=f'{HOME}/.elan/bin:/dfs/scratch0/brando9/.nvm/versions/node/v24.14.0/bin:' + os.environ['PATH'])
    with open(logf, 'a') as lf:
        try:
            return subprocess.run(cmd, input=prompt, text=True, stdout=lf, stderr=subprocess.STDOUT, timeout=TIMEOUT, env=env, cwd=W).returncode
        except subprocess.TimeoutExpired:
            lf.write('\nTIMEOUT\n'); return 124
def run_codex(lane, prompt, logf):
    if lane == 'stanford-claude': return run_claude(prompt, logf)
    argv, home = LANES[lane]
    cmd = argv + ['--ask-for-approval', 'never', 'exec', '--json', '--skip-git-repo-check', '--sandbox', 'danger-full-access',
                  '--model', 'gpt-6-astra', '--ignore-user-config', '-c', 'forced_login_method=chatgpt', '-c', f'model_reasoning_effort={EFFORT}', '-']
    env = dict(os.environ, CODEX_HOME=home, PATH=f'{HOME}/.elan/bin:/dfs/scratch0/brando9/.nvm/versions/node/v24.14.0/bin:' + os.environ['PATH'])
    with open(logf, 'a') as lf:
        try:
            p = subprocess.run(cmd, input=prompt, text=True, stdout=lf, stderr=subprocess.STDOUT, timeout=TIMEOUT, env=env, cwd=W)
            return p.returncode
        except subprocess.TimeoutExpired:
            lf.write('\nTIMEOUT\n'); return 124
def verify(t):
    p = subprocess.run(['python3', f'{W}/verify.py', t, '--out', f'{W}/receipts/{t}.json'], capture_output=True, text=True, timeout=1500)
    try: return json.loads(open(f'{W}/receipts/{t}.json').read())
    except Exception: return {'PASS': False, 'error': (p.stdout + p.stderr)[-500:]}
import threading
lock = threading.Lock(); tried = {t: set() for t in TASKS}; results = {}; pending = list(TASKS); active = set()
def attempt(t, lane, rnd):
    path = f'{W}/work/{t}/task.lean'
    state = 'it contains a `sorry` in the proof.' if 'sorry' in open(path).read() else 'the file does not compile (see compiler output); fix the proof.'
    pr = PROMPT.format(path=path, orig=f'{W}/orig/{t}/task.lean', state=state, lake=L, elan=f'{HOME}/.elan/bin', w=W, task=t)
    prev = results.get(t)
    if prev: pr += '\nPrevious attempt failed verify.py with: ' + json.dumps({k: prev.get(k) for k in ('frozen_regions_identical', 'forbidden_tokens_found', 'compile', 'kernel', 'nonvacuity')})[:1500] + '\nContinue from the current file.\n'
    rc = run_codex(lane, pr, f'{W}/logs/{t}.round{rnd}.{lane}.jsonl')
    if os.path.exists(path + '.problem'): return {'PASS': False, 'problem': open(path + '.problem').read()[:500], 'lane': lane, 'round': rnd, 'final': True}
    r = verify(t); r['lane'] = lane; r['round'] = rnd; r['codex_rc'] = rc
    print(time.strftime('%H:%M:%S'), t, 'round', rnd, lane, 'PASS' if r['PASS'] else 'FAIL', flush=True)
    return r
def worker(lane, from_back):
    while True:
        with lock:
            cand = [t for t in pending if lane not in tried[t] and t not in active]
            if not cand: 
                if not [t for t in pending if t in active]: return
                cand = None
            else:
                t = cand[-1] if from_back else cand[0]; active.add(t); tried[t].add(lane); rnd = len(tried[t]) - 1
        if cand is None: time.sleep(20); continue
        r = attempt(t, lane, rnd)
        with lock:
            active.discard(t); results[t] = r
            if r['PASS'] or r.get('final') or len(tried[t]) >= 3 or all(l in tried[t] for l in LANES): pending.remove(t)
            elif lane in tried[t] and False: pass
ths = [threading.Thread(target=worker, args=('vals-codex', True)), threading.Thread(target=worker, args=('stanford-claude', False)), threading.Thread(target=worker, args=('stanford-claude', False))]
[x.start() for x in ths]; [x.join() for x in ths]
json.dump(results, open(f'{W}/receipts/prover_summary_{TASKS[0]}.json', 'w'), indent=1)
print('DONE', {t: r['PASS'] for t, r in results.items()})
