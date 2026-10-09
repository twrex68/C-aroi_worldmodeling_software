"""Launch a command (argv list in a JSON file), cwd=the installed scripts/ dir (so bare sibling imports like
cearoi_sheet_geom_v2 resolve exactly as the installed producers expect), PYTHONPATH/CEAROI_PROJECT set so a
producer copy living OUTSIDE scripts/ (this workspace) still finds its sibling modules. Monitors elapsed time
+ peak process-tree working set via wmic (no psutil/resource on this host; same method as builder_D47FIX/
builder_G6/builder_G7/builder_P1/builder_V42).

Copied verbatim from builder_D47FIX/run_cmd.py (read-only predecessor workspace) for builder_D47V25's own
smoke tests; no behavior change.

Usage: python run_cmd.py <cmd_json_path> <log_path> <meta_json_path>
cmd_json_path: a JSON list of argv strings (argv[0] is normally "python").
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
PROJECT = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"

cmd_json_path, log_path, meta_path = sys.argv[1:4]
CMD = json.loads(Path(cmd_json_path).read_text(encoding="utf-8"))

env = dict(os.environ)
env["CEAROI_PROJECT"] = PROJECT
env["PYTHONPATH"] = SCRIPTS + (";" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")

log_fh = open(log_path, "w", encoding="utf-8")
log_fh.write("CMD: " + " ".join(CMD) + "\ncwd: " + SCRIPTS + "\n")
log_fh.flush()

t0 = time.time()
proc = subprocess.Popen(CMD, cwd=SCRIPTS, stdout=log_fh, stderr=subprocess.STDOUT, env=env)
main_pid = proc.pid
print("launched pid", main_pid, "at", time.strftime("%Y-%m-%d %H:%M:%S"))


def sample_tree_mem(root_pid):
    try:
        out = subprocess.check_output(
            ["wmic", "process", "get", "ProcessId,ParentProcessId,WorkingSetSize", "/FORMAT:CSV"],
            stderr=subprocess.DEVNULL, text=True, timeout=30)
    except Exception:
        return None
    rows = []
    for line in out.splitlines():
        line = line.strip()
        if not line or line.startswith("Node") or "ParentProcessId" in line:
            continue
        parts = line.split(",")
        if len(parts) < 4:
            continue
        try:
            _, parent, pid_, ws = parts[-4], parts[-3], parts[-2], parts[-1]
            rows.append((int(pid_), int(parent), int(ws)))
        except Exception:
            continue
    by_parent = {}
    ws_by_pid = {}
    for pid_, parent, ws in rows:
        by_parent.setdefault(parent, []).append(pid_)
        ws_by_pid[pid_] = ws
    seen = set()
    frontier = [root_pid]
    while frontier:
        nxt = []
        for p in frontier:
            if p in seen:
                continue
            seen.add(p)
            nxt.extend(by_parent.get(p, []))
        frontier = nxt
    return sum(ws_by_pid.get(p, 0) for p in seen), len(seen)


peak_bytes = 0
n_samples = 0
while True:
    rc = proc.poll()
    res = sample_tree_mem(main_pid)
    if res is not None:
        total, nproc = res
        peak_bytes = max(peak_bytes, total)
        n_samples += 1
        print(f"[{time.time()-t0:7.1f}s] tree_procs={nproc} tree_ws={total/1e9:.3f}GB peak={peak_bytes/1e9:.3f}GB rc={rc}")
    if rc is not None:
        break
    time.sleep(2)

t1 = time.time()
log_fh.close()
meta = dict(command=CMD, cwd=SCRIPTS, start_epoch=t0, end_epoch=t1, elapsed_seconds=round(t1 - t0, 3),
            return_code=proc.returncode, peak_tree_working_set_bytes=peak_bytes,
            peak_tree_working_set_gb=round(peak_bytes / 1e9, 4), n_memory_samples=n_samples, pid=main_pid,
            started_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
            ended_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t1)))
Path(meta_path).write_text(json.dumps(meta, indent=1), encoding="utf-8")
print("DONE return_code=", proc.returncode, "elapsed=", round(t1 - t0, 3), "peak_GB=", round(peak_bytes / 1e9, 4))
if proc.returncode != 0:
    sys.exit(proc.returncode)
