"""Render the pinned H41A Bash launcher with fail-closed inventory and skip checks."""

import argparse
import subprocess
import sys

from receipts import E41, blob, checked

LAUNCHER = f"{E41}/scripts/run_pairs.sh"
LAUNCHER_SHA256 = "47367f7d990d4154ca33cfeb07a199bbc390afacf73766b99060aa8209d515ee"

CHECK_INVENTORY = r'''if [[ ${1:-} == --check ]]; then
    echo "GPU UUIDs with compute processes"
    if ! nvidia-smi --query-compute-apps=gpu_uuid,pid --format=csv,noheader |
         awk -F, 'NF && !seen[$1]++ { print $1 }'; then
        echo "Compute-process inventory failed" >&2
        exit 2
    fi
    exit 0
fi'''

IDLE = r'''if ! uuid=$(nvidia-smi -i "$gpu" --query-gpu=uuid --format=csv,noheader) ||
   [[ $uuid != GPU-* || $uuid == *[[:space:]]* ]]; then
    echo "GPU UUID query failed or returned an invalid UUID" >&2
    exit 2
fi
idle() {
    local name pids free
    name=$(nvidia-smi -i "$uuid" --query-gpu=name --format=csv,noheader) || return 1
    [[ $name == 'NVIDIA H200' ]] || return 1
    if ! pids=$(nvidia-smi -i "$uuid" --query-compute-apps=pid --format=csv,noheader); then
        echo "Compute-process query failed for the selected GPU" >&2
        return 1
    fi
    [[ -z $pids ]] || return 1
    free=$(nvidia-smi -i "$uuid" --query-gpu=memory.free --format=csv,noheader,nounits) || return 1
    [[ $free =~ ^[0-9]{1,9}$ ]] && (( 10#$free > 140000 ))
}
verify_done() {
    local manifest
    manifest=$(cat verified.sha256) || return 1
    # Validate the canonical digest format and exact file set before any file is hashed.
    if ! printf '%s\n' "$manifest" | LC_ALL=C awk '
        BEGIN {
            expected["log.jsonl"] = expected["rollouts.jsonl"] = expected["raw.jsonl"] = 1
            expected["ckpt_u048/model/model.safetensors"] = 1
        }
        {
            digest = substr($0, 1, 64)
            file = substr($0, 67)
            if (length(digest) != 64 || digest ~ /[^0-9a-f]/ ||
                substr($0, 65, 2) != "  " || !(file in expected) || seen[file]++) bad = 1
        }
        END { exit (NR != 4 || bad) }
    '; then
        echo "Expected four unique artifact checksums" >&2
        return 1
    fi
    printf '%s\n' "$manifest" | sha256sum --strict -c -
}'''

SKIP = r'''        if [[ -f "$run/verified.sha256" ]]; then
            (cd "$run" && verify_done) || { echo "Retain and reconcile $run" >&2; exit 3; }
            continue
        fi'''


def render():
    shell = checked(blob(LAUNCHER), LAUNCHER_SHA256).decode()
    uuid_start = shell.index("uuid=$(nvidia-smi")
    idle_end = shell.index("\n}", uuid_start) + len("\n}")
    replacements = (
        ("--query-gpu=index,name,uuid,memory.used,utilization.gpu",
         "--query-gpu=index,name,uuid,memory.used,memory.free,utilization.gpu"),
        ('if [[ ${1:-} == --check ]]; then exit 0; fi', CHECK_INVENTORY),
        (shell[uuid_start:idle_end], IDLE),
        ('        if [[ -f "$run/verified.sha256" ]]; then (cd "$run" && sha256sum -c verified.sha256); continue; fi',
         SKIP),
        ('echo "Device occupied"', 'echo "Device eligibility check failed"'),
    )
    for old, new in replacements:
        if old not in shell:
            raise ValueError("Pinned launcher layout changed")
        shell = shell.replace(old, new)
    subprocess.run(["bash", "-n"], input=shell, text=True, check=True)
    return shell


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    sys.stdout.write(render())
