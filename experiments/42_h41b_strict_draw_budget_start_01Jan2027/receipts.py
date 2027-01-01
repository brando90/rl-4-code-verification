"""Read allowlisted experiment 41 artifacts from the pinned local Git source."""

import hashlib
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "8d329738421f8a2af78b967beb36d0557be48f8c"
E41 = "experiments/41_paired_h200_grpo_joint_validation_start_30Dec2026"
RESULTS = f"{E41}/expt_v1/results"
VALIDATION_IDS = (
    "experiments/08_qwen3_base_matched_lean_sft_opus55_astra_teachers_vbv1_train_val_test"
    "/expt_v1/results/split/vbv1_validation_task_ids.txt"
)


def blob(path):
    return subprocess.check_output(
        ["git", "show", f"{SOURCE}:{path}"],
        cwd=ROOT,
        env=dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1"),
    )


def checked(data, digest):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Pinned receipt digest mismatch")
    return data
