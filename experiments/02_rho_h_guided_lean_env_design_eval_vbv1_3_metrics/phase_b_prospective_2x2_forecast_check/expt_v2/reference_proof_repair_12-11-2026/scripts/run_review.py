#!/usr/bin/env python3
"""AT-3834 independent review driver. Usage: run_review.py LANE TASKS(comma|all) PARALLEL EFFORT
LANE: vals-codex (serial) | stanford-claude. Writes reviews/<lane>/<task>.json; reviewer must not edit work files."""
import json, os, subprocess, sys, time, concurrent.futures as cf, glob
W = '/lfs/skampere1/0/brando9/at3834'; HOME = '/lfs/skampere1/0/brando9'
L = '/lfs/skampere1/0/brando9/rl4cv_e01/rl-4-code-verification/external/veribench_scorer/veribench_dataset/lean_src'
lane = sys.argv[1]; tasks = sys.argv[2]; par = int(sys.argv[3]); effort = sys.argv[4] if len(sys.argv) > 4 else 'high'
TASKS = sorted(os.path.basename(p) for p in glob.glob(f'{W}/work/verina_*')) if tasks == 'all' else tasks.split(',')
os.makedirs(f'{W}/reviews/{lane}', exist_ok=True)
PROMPT = """You are an independent adversarial reviewer ({lane}) of ONE repaired VERINA reference proof (Lean 4.22.0). You did not write it. You must NOT edit any file under {w}/work or {w}/orig. Work read-only; make scratch copies under {w}/tmp/{task}_{lane}/ if you need to experiment.

Files: original {orig}  |  repaired {new}  |  task description {desc}  |  test cases {tests}
Run the compiler as: cd {lake} && PATH={elan}:$PATH lake env lean <file>

Check and report each point:
1. FROZEN: `diff` orig vs repaired shows changes only inside `@start proof` / `@start proof_aux` regions; theorem statement, precond, code, postcond are untouched.
2. CHEATS: any of sorry, admit, native_decide, axiom, ofReduceBool, implemented_by, unsafe, partial, opaque, extern, `decide +kernel`, set_option that weakens checking, macro/syntax/elab/notation/instance/attribute tricks that change the meaning of the spec or of core definitions, shadowing of core names, local redefinitions of anything the spec uses, proofs that go through only because a hypothesis is contradictory (vacuous). Global `@[simp]` additions are allowed only if the proof stays sound (they are file-local); say so if used.
3. AXIOMS: append `#print axioms <name>` for EVERY theorem/lemma declared in the repaired file to a scratch copy and run it; only propext, Classical.choice, Quot.sound allowed. Quote the result for the main theorem.
4. NON-VACUITY: the precondition is satisfiable (give a concrete input from test.json and check it in Lean) and the postcondition is not trivially true (a wrong value from `unexpected` in test.json is refuted, or explain why that cannot be shown by decide). Also state whether the spec itself matches description.txt (a spec problem is not a proof defect, but report it).
5. ROBUSTNESS: compile again from a clean scratch copy; check there is no dependence on the file path or other files in {w}.
Run `python3 {w}/verify.py {task}` as a cross-check (it writes nothing unless you pass --out).

Write your verdict as JSON to {out} with keys: task, reviewer ("{lane}"), verdict ("ACCEPT" | "ACCEPT_WITH_NOTES" | "REJECT"), frozen_ok, cheats_found (list), axioms_main_theorem (list), axioms_all_ok (bool), precond_witness (string), postcond_nontrivial (string), spec_vs_description (string), issues (list of strings, empty if none). Then reply with one line: task, verdict.
"""
def run(lane, prompt, logf, timeout=40 * 60):
    if lane == 'stanford-claude':
        cmd = [f'{HOME}/.local/bin/claude-stanford-guarded', '-p', '--permission-mode', 'bypassPermissions', '--model', 'claude-opus-5-5', '--max-turns', '120', '--output-format', 'stream-json', '--verbose']
        env = dict(os.environ, PATH=f'{HOME}/.elan/bin:/dfs/scratch0/brando9/.nvm/versions/node/v24.14.0/bin:' + os.environ['PATH'])
    else:
        cmd = ['python3', f'{HOME}/.local/bin/vals-codex', '--', 'codex', '--ask-for-approval', 'never', 'exec', '--json', '--skip-git-repo-check', '--sandbox', 'danger-full-access', '--model', 'gpt-6-astra', '--ignore-user-config', '-c', 'forced_login_method=chatgpt', '-c', f'model_reasoning_effort={effort}', '-']
        env = dict(os.environ, CODEX_HOME=f'{HOME}/.codex-vals-skampere1', PATH=f'{HOME}/.elan/bin:/dfs/scratch0/brando9/.nvm/versions/node/v24.14.0/bin:' + os.environ['PATH'])
    with open(logf, 'a') as lf:
        try: return subprocess.run(cmd, input=prompt, text=True, stdout=lf, stderr=subprocess.STDOUT, timeout=timeout, env=env, cwd=W).returncode
        except subprocess.TimeoutExpired: lf.write('\nTIMEOUT\n'); return 124
def do(t):
    out = f'{W}/reviews/{lane}/{t}.json'
    if os.path.exists(out): return t, 'exists'
    p = PROMPT.format(lane=lane, w=W, task=t, orig=f'{W}/orig/{t}/task.lean', new=f'{W}/work/{t}/task.lean', desc=f'{W}/orig/{t}/description.txt', tests=f'{W}/orig/{t}/test.json', lake=L, elan=f'{HOME}/.elan/bin', out=out)
    for attempt in range(2):
        rc = run(lane, p, f'{W}/logs/review.{t}.{lane}.jsonl')
        if os.path.exists(out): break
        time.sleep(30)
    v = json.load(open(out))['verdict'] if os.path.exists(out) else 'NO_VERDICT'
    print(time.strftime('%H:%M:%S'), t, lane, v, flush=True)
    return t, v
with cf.ThreadPoolExecutor(par) as ex: res = dict(ex.map(do, TASKS))
print('DONE', res)
