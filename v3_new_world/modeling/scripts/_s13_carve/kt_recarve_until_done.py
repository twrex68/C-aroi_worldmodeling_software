"""Until-done wrapper for the KT exhaustive re-carve (R146-2): re-runs kt_exhaustive_carve_harness.py until
every feature's results/<id>.json is ok, or a pass makes no progress (deterministic failures -> stop and report).

Handles the host's ~2%/pass transient subprocess crashes (R146-2 / host-instability memory): each pass retries
all not-ok features, so the straggler set shrinks geometrically. Does NOT survive a reboot (it is a plain
detached process, not a scheduled task -- the author has not authorized system-settings changes).

Usage: python kt_recarve_until_done.py [--wait-pid <pid>] [--max-passes 12]
Writes logs to v3_new_world/modeling/logs/kt_recarve_loop.log and a LOOP_DONE.json marker in the run dir.
"""
import argparse
import ctypes
import json
import subprocess
import sys
import time
from pathlib import Path

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
PY = r"C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe"
HARNESS = PROJECT / "v3_new_world" / "modeling" / "scripts" / "_s13_carve" / "kt_exhaustive_carve_harness.py"
CONTROL = PROJECT / "Review" / "overlays and ai output" / "S13_compositions" / "control_KTF-b1_full.json"
WORK = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "_work_s13_kt_recarve"
LEM = WORK / "lem"
RUN = WORK / "run_v1"
LOG = PROJECT / "v3_new_world" / "modeling" / "logs" / "kt_recarve_loop.log"
TOTAL_EXPECTED = 9406


def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


def pid_alive(pid):
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    h = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not h:
        return False
    try:
        code = ctypes.c_ulong()
        ok = ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    finally:
        ctypes.windll.kernel32.CloseHandle(h)


def count_ok():
    ok = fail = unreadable = 0
    results = RUN / "results"
    for p in results.glob("*.json"):
        try:
            if json.loads(p.read_text(encoding="utf-8")).get("ok"):
                ok += 1
            else:
                fail += 1
        except Exception:
            unreadable += 1
    return ok, fail, unreadable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wait-pid", type=int, default=None)
    ap.add_argument("--max-passes", type=int, default=12)
    args = ap.parse_args()

    if args.wait_pid:
        log(f"waiting for existing harness pid {args.wait_pid} to exit ...")
        while pid_alive(args.wait_pid):
            time.sleep(60)
        log(f"pid {args.wait_pid} has exited")

    prev_ok = -1
    for i in range(1, args.max_passes + 1):
        ok, fail, unreadable = count_ok()
        log(f"pass {i}: state before -- ok={ok} not_ok={fail} unreadable={unreadable} of {TOTAL_EXPECTED}")
        if ok >= TOTAL_EXPECTED:
            log("ALL FEATURES OK -- loop complete")
            break
        if ok == prev_ok:
            log(f"NO PROGRESS between passes (ok stuck at {ok}; {fail} deterministic failures?) -- stopping "
                f"for integrator review; see results/*.json with ok=false")
            break
        prev_ok = ok
        cmd = [PY, str(HARNESS), "--control", str(CONTROL), "--lem", str(LEM),
               "--out-dir", str(RUN), "--timeout-s", "600"]
        log(f"pass {i}: launching harness ...")
        t0 = time.time()
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            log(f"pass {i}: harness exited rc={r.returncode} after {(time.time()-t0)/3600:.2f} h")
        except Exception as e:
            log(f"pass {i}: wrapper exception running harness: {e}")
            time.sleep(120)
    ok, fail, unreadable = count_ok()
    marker = dict(finished=time.strftime("%Y-%m-%dT%H:%M:%S"), n_ok=ok, n_not_ok=fail,
                  n_unreadable=unreadable, total_expected=TOTAL_EXPECTED, complete=(ok >= TOTAL_EXPECTED))
    # integrator fix (2026-10-09): LOOP_DONE.json is the watchdog's completion signal -- write it ONLY on true
    # completion (an incomplete exit previously wrote it too and falsely stopped the watchdog).
    if marker["complete"]:
        (RUN / "LOOP_DONE.json").write_text(json.dumps(marker, indent=1), encoding="utf-8")
    log(f"wrapper done: {marker}")


if __name__ == "__main__":
    main()
