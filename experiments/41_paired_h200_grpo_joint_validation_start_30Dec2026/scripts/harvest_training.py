"""Collect training configurations, checkpoint hashes and deduplicated 48-update logs on skampere2."""
import hashlib
import json
from pathlib import Path

from harvest_e29c_live import summarize_run


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for data in iter(lambda: f.read(1024**2), b""):
            h.update(data)
    return h.hexdigest()


def collect(root):
    out = {"trainer": digest(root / "e29/trainer/train_e29.py"),
           "start": digest(root / "ckpt/step_658/pytorch_model.bin")}
    prompts = set()
    for arm, name in [("dr", "B_drgrpo_s2"), ("gate", "B_strict_gated_s2_h200")]:
        run = root / "e29/runs" / name / "B_s2"
        manifests = []
        for path in sorted(run.glob("run_manifest_*.json")):
            record = json.loads(path.read_text())
            hashes = record.pop("prompt_sha256")
            prompts.add(hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest())
            manifests.append({**record, "n_prompts": len(hashes), "manifest_sha256": digest(path)})
        logs = run / "log.jsonl"
        draws = run / "rollouts.jsonl"
        ckpt = run / "ckpt_u048/model/model.safetensors"
        out[arm] = {"attempts": manifests, "training": summarize_run(logs, draws),
                    "files": {str(p.relative_to(root)): digest(p) for p in (logs, draws, ckpt)}}
    if len(prompts) != 1:
        raise ValueError("Unmatched training prompt hashes")
    out["training_prompt_digest"] = prompts.pop()
    return out


if __name__ == "__main__":
    print(json.dumps(collect(Path("/lfs/skampere2/0/brando9/rl4cv_h200")), indent=2))
