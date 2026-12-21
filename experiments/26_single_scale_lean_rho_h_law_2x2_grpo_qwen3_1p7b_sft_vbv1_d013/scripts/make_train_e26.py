"""TLDR: Write train_e26.py = Exp 25 train_e25.py (left untouched) + (i) any train-set size, (ii) a cumulative generated-token budget with checkpoints at the first update crossing C/2 and C, then stop. Asserts every patch anchor exists."""
import sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
P = [
 ('        if len(self.task_ids) != 539:\n            raise RuntimeError(f"expected 539 train tasks, found {len(self.task_ids)}")',
  '        if len(self.task_ids) < 8:  # Exp 26: cells are subsets of the 539 D-013 train tasks\n            raise RuntimeError(f"too few train tasks: {len(self.task_ids)}")'),
 ('            self.state["update"] = update\n            self.state["gpu_seconds"] += now() - t_up\n',
  '            self.state["update"] = update\n            self.state["gpu_seconds"] += now() - t_up\n            self.state["e26_gen_tokens"] = int(self.state.get("e26_gen_tokens", 0)) + int(entry["generated_tokens"])\n            entry["e26_gen_tokens_total"] = self.state["e26_gen_tokens"]\n'),
 ('            if update in a.save_at or update % a.full_state_every == 0 or update == a.updates:\n                self.save_state(update, weights_only=(update not in a.save_at and update % a.full_state_every != 0))\n',
  '            if update in a.save_at or update % a.full_state_every == 0 or update == a.updates:\n                self.save_state(update, weights_only=(update not in a.save_at and update % a.full_state_every != 0))\n'
  '            if a.token_budget and not self.state.get("e26_half_update") and self.state["e26_gen_tokens"] >= a.token_budget // 2:\n'
  '                self.save_state(update, weights_only=True); self.state["e26_half_update"] = update\n'
  '                (self.run / "HALF_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "ckpt": f"ckpt_u{update:03d}"}) + "\\n")\n'
  '                self.save_state(update)\n'
  '            if a.token_budget and self.state["e26_gen_tokens"] >= a.token_budget:\n'
  '                self.save_state(update)\n'
  '                (self.run / "BUDGET_DONE.json").write_text(json.dumps({"update": update, "gen_tokens": self.state["e26_gen_tokens"], "budget": a.token_budget, "ckpt": f"ckpt_u{update:03d}"}) + "\\n")\n'
  '                jsonl_append(self.log_path, {"update": update, "event": "e26 token budget reached", "gen_tokens": self.state["e26_gen_tokens"]})\n'
  '                break\n'),
 ('    ap.add_argument("--updates", type=int, default=UPDATES)\n',
  '    ap.add_argument("--updates", type=int, default=UPDATES)\n    ap.add_argument("--token-budget", type=int, default=0, help="Exp 26: stop at the first update whose cumulative generated tokens reach this; checkpoint at C/2 too")\n'),
]
for a, b in P:
    assert s.count(a) == 1, f"anchor not unique/found: {a[:70]!r}"
    s = s.replace(a, b)
open(dst, "w").write(s)

# A13: duplicate-task-safe scoring job dirs (see AMENDMENTS A13)
OLD_LOOP = '''        procs, outs, jobnames = {}, {}, {}
        for c in range(S):  # shard the update's tasks by slot so one update runs 8*S scorer processes at once (96-core hosts)
            shard_rows = [r for r in rows if r["slot"] % S == c]
            if not shard_rows:
                continue
            jobs = materialize_jobs(shard_rows, jobs_root, f"{name}c{c}")
            for k, job in jobs.items():
                out = self.run / "scores" / f"{name}c{c}_s{k}"
                out.mkdir(parents=True, exist_ok=True)
                if self.smooth:
                    cmd = [sys.executable, str(E20 / "code/partial_credit_fixedpath.py"), "--job-dir", str(job),
                           "--out", str(out / f"partial_{name}c{c}_s{k}.json"), "--evidence-root", str(out / "compiler_diagnostics")]
                else:
                    cmd = ["bash", str(E20 / "code/score_e20.sh"), str(job), str(self.args.pack), str(out)]
                procs[(c, k)] = subprocess.Popen(cmd, stdout=open(out / "stdout.log", "w"), stderr=subprocess.STDOUT, env=env)
                outs[(c, k)] = out
                jobnames[(c, k)] = f"{name}c{c}_s{k}"
'''
NEW_LOOP = '''        procs, outs, jobnames, rowjob = {}, {}, {}, {}
        for c in range(S):  # shard the update's tasks by slot so one update runs 8*S scorer processes at once (96-core hosts)
            shard_rows = [r for r in rows if r["slot"] % S == c]
            if not shard_rows:
                continue
            # A13: a job dir holds one trial per task, but the prompt stream can repeat a task inside one update
            # (pool 104, 16 groups per update: the permutation wraps mid-update). Split repeats into extra job dirs.
            parts: list[list[dict]] = []
            for r in shard_rows:
                for p in parts:
                    if not any(int(q["sample_idx"]) == int(r["sample_idx"]) and q["task_id"] == r["task_id"] for q in p):
                        p.append(r); break
                else:
                    parts.append([r])
            for d, part in enumerate(parts):
                tag = f"{name}c{c}" + (f"d{d}" if d else "")
                jobs = materialize_jobs(part, jobs_root, tag)
                for r in part:
                    rowjob[(r["batch"], r["slot"], r["sample_idx"])] = (c, d, int(r["sample_idx"]))
                for k, job in jobs.items():
                    jk = (c, d, k)
                    out = self.run / "scores" / f"{tag}_s{k}"
                    out.mkdir(parents=True, exist_ok=True)
                    if self.smooth:
                        cmd = [sys.executable, str(E20 / "code/partial_credit_fixedpath.py"), "--job-dir", str(job),
                               "--out", str(out / f"partial_{tag}_s{k}.json"), "--evidence-root", str(out / "compiler_diagnostics")]
                    else:
                        cmd = ["bash", str(E20 / "code/score_e20.sh"), str(job), str(self.args.pack), str(out)]
                    procs[jk] = subprocess.Popen(cmd, stdout=open(out / "stdout.log", "w"), stderr=subprocess.STDOUT, env=env)
                    outs[jk] = out
                    jobnames[jk] = f"{tag}_s{k}"
'''
def patch(path):
    s = open(path).read()
    if "A13" in s:
        print("already patched", path); return
    assert s.count(OLD_LOOP) == 1, "loop anchor"
    s = s.replace(OLD_LOOP, NEW_LOOP)
    reps = [
        ('            c = r["slot"] % S\n            key = (r["batch"], r["slot"], k)\n',
         '            c = r["slot"] % S\n            key = (r["batch"], r["slot"], k)\n            jk = rowjob.get(key, (c, 0, k))  # A13\n'),
        ('elif rc[(c, k)] != 0:', 'elif rc[jk] != 0:'),
        ('rec.update(status="unresolved_measurement", note=f"scorer rc={rc[(c, k)]}"', 'rec.update(status="unresolved_measurement", note=f"scorer rc={rc[jk]}"'),
        ('data = json.loads((outs[(c, k)] / f"partial_{jobnames[(c, k)]}.json").read_text())', 'data = json.loads((outs[jk] / f"partial_{jobnames[jk]}.json").read_text())'),
        ('per = read_scorer_per_task(glob.glob(str(outs[(c, k)] / "*_per_task.csv"))[0])', 'per = read_scorer_per_task(glob.glob(str(outs[jk] / "*_per_task.csv"))[0])'),
    ]
    for a, b in reps:
        assert s.count(a) == 1, ("anchor", a)
        s = s.replace(a, b)
    open(path, "w").write(s)
    print("patched", path)

patch(dst)
print("wrote", dst)
