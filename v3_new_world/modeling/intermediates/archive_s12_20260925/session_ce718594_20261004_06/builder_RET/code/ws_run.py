"""builder_RET -- timed subprocess runner. No psutil, no `resource` module on this Windows host (checked: both
ModuleNotFoundError) -- reusing the project's own established wmic-based process-tree working-set sampler (the
same method builder_G6/G7/P1/V42/W2's ws_common.py already uses), reimplemented here read-only (not imported from
another builder's workspace at runtime)."""
import os
import subprocess
import time
from pathlib import Path

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"


def _sample_tree_working_set(root_pid):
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


def run_timed(cmd, log_path, cwd=None, poll_s=0.3):
    env = dict(os.environ)
    env["CEAROI_PROJECT"] = str(PROJECT)
    env["PYTHONPATH"] = str(SCRIPTS) + (";" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    log_fh = open(log_path, "w", encoding="utf-8")
    log_fh.write("CMD: " + " ".join(str(c) for c in cmd) + "\ncwd: " + str(cwd or SCRIPTS) + "\n")
    log_fh.flush()
    t0 = time.time()
    proc = subprocess.Popen([str(c) for c in cmd], cwd=str(cwd or SCRIPTS), stdout=log_fh,
                             stderr=subprocess.STDOUT, env=env)
    peak_bytes, n_samples = 0, 0
    while True:
        rc = proc.poll()
        res = _sample_tree_working_set(proc.pid)
        if res is not None:
            total, _n = res
            peak_bytes = max(peak_bytes, total)
            n_samples += 1
        if rc is not None:
            break
        time.sleep(poll_s)
    t1 = time.time()
    log_fh.close()
    return dict(elapsed_seconds=round(t1 - t0, 3), peak_ws_gb=round(peak_bytes / 1e9, 4),
                return_code=proc.returncode, n_samples=n_samples, pid=proc.pid)
