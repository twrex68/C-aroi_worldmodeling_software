"""Generic: launch any command, log its stdout/stderr, and track elapsed time + peak process-tree memory (wmic,
no psutil/resource available on this host). Usage:
    python run_generic_and_monitor.py <cmd_json_path> <cwd> <log_path> <meta_json_path>
cmd_json_path holds a JSON list of argv strings.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

cmd_json_path, cwd, log_path, meta_path = sys.argv[1:5]
CMD = json.loads(Path(cmd_json_path).read_text(encoding="utf-8"))

log_fh = open(log_path, "w", encoding="utf-8")
log_fh.write("CMD: " + " ".join(CMD) + "\n")
log_fh.flush()

t0 = time.time()
proc = subprocess.Popen(CMD, cwd=cwd, stdout=log_fh, stderr=subprocess.STDOUT)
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
        if not line or "ParentProcessId" in line:
            continue
        parts = line.split(",")
        if len(parts) < 4:
            continue
        try:
            rows.append((int(parts[-2]), int(parts[-3]), int(parts[-1])))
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
    time.sleep(10)

t1 = time.time()
log_fh.close()
meta = dict(command=CMD, cwd=cwd, start_epoch=t0, end_epoch=t1, elapsed_seconds=t1 - t0,
            return_code=proc.returncode, peak_tree_working_set_bytes=peak_bytes,
            peak_tree_working_set_gb=peak_bytes / 1e9, n_memory_samples=n_samples, pid=main_pid,
            started_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
            ended_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t1)))
Path(meta_path).write_text(json.dumps(meta, indent=1), encoding="utf-8")
print("DONE return_code=", proc.returncode, "elapsed=", t1 - t0, "peak_GB=", peak_bytes / 1e9)
