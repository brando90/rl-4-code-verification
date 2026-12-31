"""Record aggregate H200 occupancy without exposing other users or process IDs."""

import json, datetime as dt, subprocess


def cli(*argv):
    return subprocess.check_output(argv, text=True).strip()


gpus = cli(
    "nvidia-smi", "--query-gpu=index,uuid,name,memory.used,utilization.gpu", "--format=csv,noheader,nounits"
)
usage = cli("nvidia-smi", "--query-compute-apps=gpu_uuid,pid", "--format=csv,noheader,nounits")
gpu_rows = []
for line in gpus.splitlines():
    i, uid, name, mem, util = line.split(", ")
    gpu_rows.append(
        dict(
            index=int(i),
            model=name,
            memory_mib=int(mem),
            utilization_pct=int(util),
            compute_processes=sum(x.startswith(uid + ",") for x in usage.splitlines()),
        )
    )
print(
    json.dumps(
        dict(
            time_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            host=cli("hostname"),
            gpus=gpu_rows,
        ),
        indent=2,
    )
)
