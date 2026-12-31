"""Release only orphaned Lean processes tied to a timed-out command in this scoring run."""
import json
import os
import select
import signal
import sys
from pathlib import Path


def main(group):
    work = Path(__file__).resolve().parent
    timed_out = set()
    for path in work.glob("parts/*/scores/compiler_diagnostics/call_*/execution.json"):
        call = json.loads(path.read_text())
        if call["state"] == "TIMEOUT" and call["timed_out"]:
            timed_out.add(tuple(call["command"][3:]))
    released = []
    for path in Path("/proc").glob("[0-9]*"):
        fd = None
        try:
            if path.stat().st_uid != os.getuid():
                continue
            pid = int(path.name)
            if os.getpgid(pid) != group:
                continue
            fd = os.pidfd_open(pid)
            stat = (path / "stat").read_text().split()
            if stat[1] != "(lean)" or stat[3] != "1" or int(stat[4]) != group:
                continue
            argv = (path / "cmdline").read_bytes().decode().strip("\0").split("\0")
            if tuple(argv[1:]) not in timed_out:
                print("Unmatched orphan, no action", pid)
                continue
            signal.pidfd_send_signal(fd, signal.SIGTERM)
            if not select.select([fd], [], [], 5)[0]:
                raise RuntimeError(f"Lean {pid} did not exit")
            released.append(pid)
        except (ProcessLookupError, FileNotFoundError):
            pass
        finally:
            if fd is not None:
                os.close(fd)
    print(json.dumps({"group": group, "timeout_commands": len(timed_out), "released": released}))


if __name__ == "__main__":
    main(int(sys.argv[1]))
