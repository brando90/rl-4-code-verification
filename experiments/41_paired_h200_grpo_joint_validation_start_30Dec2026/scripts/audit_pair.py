"""Run the unchanged experiment 40 joint audit on each seed-2 arm with validation-only suites."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json

import audit_seed0 as audit
from score_control import ROOT, require, sha


def run(arm):
    work = ROOT / arm
    audit.NEW = audit.ROOT = work
    audit.LOG = work / "probes"
    # The historical driver expects a bundle at this location. Supply only the validation suites.
    audit.erasure.WORK_E30 = ROOT / "validation"
    manifest = audit.erasure.WORK_E30 / "e12/expt_v1/results/hidden_tests_manifest.json"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    if not manifest.exists():
        manifest.symlink_to(ROOT / "suites.json")
    require(sha(manifest) == json.loads((ROOT / "inputs.json").read_text())["suites"], "Suite digest")
    # audit_seed0 uses dr.csv as a fixed input name. Each invocation has a separate working tree.
    source = work / ("strict.csv" if arm == "dr" else "first.csv")
    link = work / "dr.csv"
    if not link.exists():
        link.symlink_to(source)
    require(link.resolve() == source, "Wrong arm")
    require(not (work / "audit.csv").exists(), "Already audited")
    audit.ThreadPoolExecutor = lambda max_workers: ThreadPoolExecutor(max_workers=min(6, max_workers))

    audit.main()
    evidence = {}
    for path in sorted(audit.LOG.glob("*/process.json")):
        record = json.loads(path.read_text())
        require(sha(path.parent / "source.lean") == record["source"], "Changed probe source")
        require(record["status"] in ("ok", "error", "timeout"), "Unfinished probe")
        evidence[path.parent.name] = [record["status"], record["returncode"], sha(path),
                                      sha(path.parent / "stdout"), sha(path.parent / "stderr")]
    require(len(evidence) == json.loads((work / "audit_provenance.json").read_text())["invocations"],
            "Probe count mismatch")
    (work / "probes.json").write_text(json.dumps(evidence, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("arm", choices=("gate", "dr"))
    run(p.parse_args().arm)
