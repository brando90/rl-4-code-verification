"""TLDR: Turn one gen_score.sh output dir into per-response rows (task_id, sample k, strict reward, generated_tokens, admitted) using the same strict rule as Exp 25's eval_score_jobs.py."""
import glob, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])  # $ROOT/code (eval_score_jobs.py)
sys.path.insert(0, str(Path(sys.argv[3]).parent / "grading" / "rl4cv" / "src"))  # same rl4cv as the Exp 25 scorer
from eval_score_jobs import lean_row  # noqa: E402
from rl4cv.rewards import reward_kernel_binary  # noqa: E402
from rl4cv.veribench.jobs import read_scorer_per_task, scored_response  # noqa: E402
out, label = Path(sys.argv[1]), sys.argv[2]
gen = {}
for l in open(out / "raw.jsonl"):
    r = json.loads(l); gen[(r["task_id"], int(r["sample_idx"]))] = r
rows = []
ks = sorted({k for _, k in gen})
for k in ks:
    csvs = glob.glob(str(out / "scores" / f"e26_{label}_s{k}" / "*_per_task.csv"))
    per = read_scorer_per_task(csvs[0]) if csvs else {}
    job = out / "jobs" / f"e26_{label}_s{k}"
    for (t, kk), g in gen.items():
        if kk != k: continue
        row = per.get(t)
        r = reward_kernel_binary(scored_response(row, lean_row(job, t))) if (row and row.get("scoring_status") == "scored") else 0.0
        rows.append({"task_id": t, "k": k, "reward": float(r), "generated_tokens": int(g["generated_tokens"]), "admitted": bool(g["admitted"]),
                     "scored": bool(row and row.get("scoring_status") == "scored")})
with open(out / "rows.jsonl", "w") as fh:
    for r in rows: fh.write(json.dumps(r) + "\n")
print(json.dumps({"rows": len(rows), "strict": sum(r["reward"] for r in rows), "scored": sum(r["scored"] for r in rows)}))
