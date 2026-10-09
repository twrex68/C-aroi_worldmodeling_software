"""v42 builder: launch a named driver script on a window with the recorded ET driver args (+ the medium-update
flags), monitor elapsed time + peak process-tree memory (no psutil/resource on this host -- wmic snapshots, same
method proof 1 used). Usage:
  python run_and_monitor42.py <driver_py> <field_dir> <out_dir> <work_dir> <tag> <log_path> <meta_json_path>
      <y0> <x0> <h> <w> [extra args...]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

SCRIPTS = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts"
RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
PROJECT = r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding"

driver_py, field_dir, out_dir, work_dir, tag, log_path, meta_path = sys.argv[1:8]
y0, x0, h, w = sys.argv[8:12]
extra = sys.argv[12:]

REGION_KINDS = str(RF / "rough_region_bindings_20260926_v2" / "rough_region_bindings_all_v2.json")

CMD = [
    "python", driver_py,
    "--slug", "ela_tarem",
    "--field", field_dir,
    "--out", out_dir,
    "--work", work_dir,
    "--window", y0, x0, h, w,
    "--iso-mode", "fine",
    "--kalp", "1.25e-3",
    "--u0", "6e-4",
    "--D", "0.3",
    "--acc-scale", "1.0",
    "--dt", "1e5",
    "--max-steps", "600",
    "--workers", "8",
    "--upland-steps", "300",
    "--family-rough",
    "--family-rough-v", "2",
    "--upl-t", "2:25,3:12",
    "--plateau-hill-ceiling",
    "--plateau-hill-base-fit",
    "--pass-saddles",
    "--lone-prominence",
    "--upland-u-headroom",
    "--upland-peak-fit",
    "--pass-ramp",
    "--region-kinds", REGION_KINDS,
    "--region-kind-set", "hill and valley:0.35:50,rolling:0.35:50,raised ridge and hill:0.55:35,canyon and hill:0.55:35",
    "--hill-headroom", "margin=150;sloc=30",
    "--fit-texture-preserve",
    "--ftp-guard",
    "--fjord-detail",
    "--fjord-detail-set", "rel=24:0;kvar=0;peakfit=1;t=50",
    "--tag", tag,
] + list(extra)

Path(work_dir).mkdir(parents=True, exist_ok=True)
print("COMMAND:", CMD)
env = dict(__import__("os").environ)
env["CEAROI_PROJECT"] = PROJECT
env["PYTHONPATH"] = SCRIPTS + (";" + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")

log_fh = open(log_path, "w", encoding="utf-8")
log_fh.write("CMD: " + " ".join(CMD) + "\n")
log_fh.flush()

t0 = time.time()
proc = subprocess.Popen(CMD, cwd=SCRIPTS, stdout=log_fh, stderr=subprocess.STDOUT, env=env)
main_pid = proc.pid
print("launched pid", main_pid, "at", time.strftime("%Y-%m-%d %H:%M:%S"))

peak_bytes = 0
n_samples = 0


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
    total = sum(ws_by_pid.get(p, 0) for p in seen)
    return total, len(seen)


while True:
    rc = proc.poll()
    res = sample_tree_mem(main_pid)
    if res is not None:
        total, nproc = res
        if total > peak_bytes:
            peak_bytes = total
        n_samples += 1
        elapsed = time.time() - t0
        print(f"[{elapsed:7.1f}s] tree_procs={nproc} tree_ws={total/1e9:.3f} GB peak={peak_bytes/1e9:.3f} GB rc={rc}")
    if rc is not None:
        break
    time.sleep(5)

t1 = time.time()
log_fh.close()

meta = dict(command=CMD, cwd=SCRIPTS, tag=tag, field_dir=field_dir, out_dir=out_dir, work_dir=work_dir,
            start_epoch=t0, end_epoch=t1, elapsed_seconds=t1 - t0, return_code=proc.returncode,
            peak_tree_working_set_bytes=peak_bytes, peak_tree_working_set_gb=peak_bytes / 1e9,
            n_memory_samples=n_samples, pid=main_pid,
            started_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
            ended_at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t1)))
Path(meta_path).write_text(json.dumps(meta, indent=1), encoding="utf-8")
print("DONE return_code=", proc.returncode, "elapsed=", t1 - t0, "peak_GB=", peak_bytes / 1e9)
