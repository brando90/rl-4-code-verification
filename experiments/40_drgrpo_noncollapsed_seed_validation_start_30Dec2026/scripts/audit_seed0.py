"""Reapply experiments 12 and 39 to two fixed validation draws with durable Lean diagnostics."""
import csv
import hashlib
import json
import os
import re
import signal
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from score_seed0 import NEW, ROOT, raw_grid, require, sha, validation
import run_e39_spec_coupling as erasure
from run_e30b_hidden_tests import FastRuntimeV2

LOG = ROOT / "probes"


def logged_lean(path, timeout, extra=(), modules=None):
    """Retain source, output streams, partial timeout output and compiler status."""
    out = LOG / path.stem
    out.mkdir(exist_ok=True)
    (out / "source.lean").write_bytes(path.read_bytes())
    args = [str(erasure.LAKE_BIN), "env", "lean", "-j", "1", *extra, str(path)]
    env = os.environ.copy()
    if modules:
        env["LEAN_PATH"] = str(modules)
    record = {"command": args, "source": sha(path), "returncode": None, "status": "unknown"}
    meta = out / "process.json"
    meta.write_text(json.dumps(record))
    start = time.monotonic()
    with (out / "stdout").open("wb") as stdout, (out / "stderr").open("wb") as stderr:
        p = subprocess.Popen(args, env=env, cwd=erasure.LAKE_DIR, stdout=stdout,
                             stderr=stderr, start_new_session=True)
        try:
            rc = p.wait(timeout)
            status = "ok" if rc == 0 else "error"
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            rc = p.wait()
            status = "timeout"
    record.update(returncode=rc, status=status, seconds=time.monotonic() - start)
    meta.write_text(json.dumps(record))
    output = (out / "stdout").read_text(errors="replace")
    return record, output


class LoggedRuntime(FastRuntimeV2):
    def lean(self, path, extra=()):
        record, output = logged_lean(path, self.timeout, extra, self.root / "modules")
        record["outputs"] = {int(i): x == "true" for i, x in
                             re.findall(r"^E12_TEST_(\d+)=(true|false)$", output, re.M)}
        return record


def compile_probe(code, tmp_dir, tag, timeout=60):
    path = tmp_dir / (tag + ".lean")
    path.write_text(code)
    record, output = logged_lean(path, timeout)
    rc = record["returncode"]
    # A killed process or a system error is never proof sensitivity.
    if record["status"] == "timeout" or rc not in (0, 1) or (rc and "error" not in output):
        return 124, "unknown"
    return rc, output[-400:]


def main():
    ids = validation()
    raw = raw_grid(NEW / "raw.jsonl", ids, 16)
    with (ROOT / "dr.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if int(r["k"]) < 2]
    require(len(rows) == 270 and {(r["task_id"], int(r["k"])) for r in rows}
            == {(t, k) for t in ids for k in range(2)}, "Incomplete audit panel")
    manifest = erasure.WORK_E30 / "e12/expt_v1/results/hidden_tests_manifest.json"
    suites = {r["task_id"]: r for r in json.loads(manifest.read_text())["tasks"] if r["task_id"] in ids}
    LOG.mkdir(exist_ok=True)
    version = subprocess.check_output([erasure.LAKE_BIN, "env", "lean", "--version"],
                                      cwd=erasure.LAKE_DIR, text=True)
    require("4.22.0" in version, "Wrong Lean version")
    (LOG / "compiler.txt").write_text(version)
    rt = LoggedRuntime(ROOT / "hidden", erasure.LAKE_DIR, erasure.LAKE_BIN, timeout=120)
    erasure.compile_lean_snippet = compile_probe
    cache = ROOT / "cache"
    cache.mkdir(exist_ok=True)
    jobs = {}
    for r in rows:
        if r["strict"] == "1":
            tid = r["task_id"]
            src = raw[tid, int(r["k"])]["lean"]
            key = hashlib.sha256((tid + "\0" + src).encode()).hexdigest()
            jobs[key] = (tid, src)
            r["source_id"] = key

    def examine(key):
        tid, src = jobs[key]
        suite = suites.get(tid)
        hp = cache / (key + ".hidden.json")
        if not hp.exists():
            h = rt.evaluate(suite, src, "E40H" + key, erasure.adapter_v2) if suite and suite["n_tests"] else {}
            hp.write_text(json.dumps(h))
        h = json.loads(hp.read_text())
        targets, how = erasure.resolve_target_defs(src, suite)
        e = erasure.evaluate_single_file(src, targets, how, cache, cache, key)
        return {"n_eval": h.get("n_evaluable", 0), "n_pass": h.get("n_pass", 0),
                "full": int(bool(h.get("fully_applicable"))),
                "hidden_pass": int(bool(h.get("fully_applicable") and h.get("hidden_all_pass") is True)),
                **{k: e[k] for k in ("status", "b0_rc", "m1_nothm_rc", "m1_target_rc")}}

    with ThreadPoolExecutor(max_workers=20) as pool:
        results = dict(zip(jobs, pool.map(examine, jobs)))
    cols = ["task_id", "k", "strict", "source_id", "n_eval", "n_pass", "full", "hidden_pass",
            "status", "b0_rc", "m1_nothm_rc", "m1_target_rc"]
    with (ROOT / "audit.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, cols, lineterminator="\n", extrasaction="ignore")
        writer.writeheader()
        for r in rows:
            writer.writerow({**r, **results.get(r.get("source_id"), {"status": "not_strict"})})
    evidence = {"lean": version.strip(), "hidden_manifest": sha(manifest),
                "adapter": sha(Path(erasure.adapter_v2.__file__)), "unique": len(jobs),
                "invocations": len(list(LOG.glob("*/process.json")))}
    (ROOT / "audit_provenance.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(evidence)


if __name__ == "__main__":
    main()
