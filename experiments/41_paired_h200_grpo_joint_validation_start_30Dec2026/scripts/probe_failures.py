"""Account for every nonzero probe return outside the intentional target-erasure failure."""

import hashlib
import json
from pathlib import Path


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inventory(work):
    probes = json.loads((work / "probes.json").read_text())
    details = {}
    for name, (status, rc, meta, stdout, stderr) in probes.items():
        if status == "ok" or name.endswith("_m1t"):
            continue
        probe = work / "probes" / name
        source = name.removeprefix("E40H").split("_")[0]
        cache = work / "cache" / f"{source}.hidden.json"
        counts = json.loads(cache.read_text())
        actual = [digest(probe / fn) for fn in ("process.json", "stdout", "stderr")]
        if actual != [meta, stdout, stderr] or rc != 1:
            raise ValueError(name)
        stream = (probe / "stdout").read_text(errors="replace")
        if name.endswith("_Bridge") and "type mismatch" in stream:
            cause = "hidden bridge type mismatch"
        elif name.endswith("_m1nt") and "failed to unfold" in stream:
            cause = "theorem-free erasure control failed to unfold"
        else:
            raise ValueError(name)
        details[name] = dict(source=source, cause=cause, hidden_sha256=digest(cache),
                             **{k: counts[k] for k in ("n_tests", "n_evaluable", "n_pass", "fully_applicable")})
    return details


if __name__ == "__main__":
    print(json.dumps({k: inventory(Path(k)) for k in ("dr", "gate")}, indent=2, sort_keys=True))
