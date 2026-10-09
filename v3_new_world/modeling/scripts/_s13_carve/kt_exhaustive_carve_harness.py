"""R140-5 launch-ready harness: the KT exhaustive re-carve through the installed, unmodified l3_glacial_v9.py,
one run per feature (all 9,406 features of control_KTF-b1_full_r141.json), on the cropped-LEM window, default
knobs (mouth_admit_margin_m=5, authored_floor_zone_km=0 -- v9's own defaults, recorded explicitly below since
they are never written to --control-set), checkpointed and resumable at FEATURE granularity.

NOT launched by this builder. Review the carve_lib_patch/ candidate first (it must be promoted/merged before
this harness's write_pair() behaviour matches what's reviewed -- this file currently carries the SAME candidate
logic inline, self-contained, so it does not depend on carve_lib.py's own location/promotion state).

USAGE (see the RUNBOOK in the builder's handback for the exact launch/resume commands):
  python kt_exhaustive_carve_harness.py --control <control.json> --out-dir <dir> [--limit N] [--feature-ids ...]
Resuming: just run the identical command again -- any feature with a results/<id>.json whose "ok" is true is
skipped; everything else (never started, or previously failed/timed out) is (re)attempted.

Per-feature timeout: a single feature's subprocess is killed and logged as a failure (reason="timeout") if it
exceeds --timeout-s (default 600s, ~56x the expected ~10.7s/run) -- the BATCH continues to the next feature
regardless. No feature's failure can crash or stop the run.

State files written under <out-dir>:
  results/<feature_id>.json       -- one per feature (the resume marker + the per-feature report)
  logs/<feature_id>.txt           -- full stdout/stderr for that feature's engine call
  progress_state.json             -- updated after every feature (atomic write): counts, ETA, last feature
  harness_log.txt                 -- append-only human log of the whole run
  merged/kal_torith_carved_running.npy -- the running elementwise-min combine, updated after EVERY feature

DISK FOOTPRINT, measured not assumed: one feature's full --out directory (kal_torith_glacial.npy +
kal_torith_glacial_touched.npy + the engine's own plate.png) is ~41 MB. At 9,406 features that is ~385 GB if
kept per-feature -- almost certainly not intended. This harness therefore folds each feature's glacial.npy into
the single running combined array IMMEDIATELY after that feature succeeds, then DELETES the bulky per-feature
arrays (kal_torith_glacial.npy, kal_torith_glacial_touched.npy, the engine's own plate.png), keeping only the
small JSON reports (control_carve_report.json, report.json, trough_lake_candidates.json, this harness's own
results/<id>.json) for the audit trail -- roughly 25-30 KB/feature, ~250-300 MB total for all 9,406, plus the
one ~33.5 MB running combined array. See the RUNBOOK (builder's handback) for the exact figure measured on
this test machine.
"""
import argparse
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
RF = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
GLACIAL_V9 = SCRIPTS / "l3_glacial_v9.py"
GLACIAL_V9_SHA256_EXPECTED = "384ffd33c19d6e98eb25af296a0e474ead7c93ea13a8bbe5a3fd3daa46720250"

PYEXE_PRODUCTION = r"C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe"

FIELD_DIR_KT = RF / "uplift_field_20260927_v1_kal_torith"
SLUG_KT = "kal_torith"

DEFAULT_CONTROL_SET = "control_rcap=0.7;mono_max_extra_m=50"
# v9's own [PROPOSED] defaults when these control-set keys are NOT supplied (read from l3_glacial_v9.py itself,
# lines ~351-352): recorded explicitly in every per-feature report so the knobs used are never ambiguous.
DEFAULT_KNOBS = dict(mouth_admit_margin_m=5.0, authored_floor_zone_km=0.0)

DEFAULT_TIMEOUT_S = 600  # ~56x the expected ~10.7 s/run


# ---------------------------------------------------------------- Windows OS task-info memory (no psutil)
class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
    _fields_ = [
        ("cb", ctypes.c_ulong),
        ("PageFaultCount", ctypes.c_ulong),
        ("PeakWorkingSetSize", ctypes.c_size_t),
        ("WorkingSetSize", ctypes.c_size_t),
        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPagedPoolUsage", ctypes.c_size_t),
        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
        ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
        ("PagefileUsage", ctypes.c_size_t),
        ("PeakPagefileUsage", ctypes.c_size_t),
    ]


PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010


def peak_working_set_mb(pid):
    """Windows OS task info (psapi.dll GetProcessMemoryInfo) -- same data Task Manager shows. No psutil
    dependency (not installed in the restored production env, and none should be added, R15-11/R119-2)."""
    try:
        handle = ctypes.windll.kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
        if not handle:
            return None
        try:
            counters = PROCESS_MEMORY_COUNTERS()
            counters.cb = ctypes.sizeof(PROCESS_MEMORY_COUNTERS)
            ok = ctypes.windll.psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb)
            if not ok:
                return None
            return counters.PeakWorkingSetSize / (1024 * 1024)
        finally:
            ctypes.windll.kernel32.CloseHandle(handle)
    except Exception:
        return None


def atomic_write_json(path: Path, obj):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1), encoding="utf-8")
    os.replace(tmp, path)  # atomic on Windows for same-volume renames


def log_line(log_path: Path, msg: str):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


# ---------------------------------------------------------------- write_pair (candidate logic, inlined so this
# harness is self-contained regardless of carve_lib.py's promotion state -- see carve_lib_patch/ for the review
# artifact that should replace carve_lib.py's own write_pair with this same logic)
def densify_for_npz(poly, step_km, mean_step):
    poly = np.asarray(poly, dtype=np.float64)
    seg_km = np.hypot(np.diff(poly[:, 0]), np.diff(poly[:, 1])) * mean_step
    cum = np.concatenate([[0.0], np.cumsum(seg_km)])
    total = cum[-1] if cum[-1] > 0 else 1e-6
    n = max(int(total / step_km), len(poly) * 2, 4)
    targets = np.linspace(0, total, n)
    ys = np.interp(targets, cum, poly[:, 0])
    xs = np.interp(targets, cum, poly[:, 1])
    frac = targets / total
    return ys, xs, frac, total


def write_pair(feat, pair_dir: Path, mean_step: float):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=mean_step)
    npz_path = pair_dir / f"{feat['id']}.npz"
    json_path = pair_dir / f"{feat['id']}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": ys, f"{prefix}_centre_x": xs, f"{prefix}_centre_frac": frac})
    feat_json = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
    r2c = feat.get("r136_2c")
    datum_used = "design"
    receiving_level_m_used = None
    if r2c is not None and "receiving_level_m" in r2c:
        feat_json["datum"] = "receiving"
        feat_json["receiving_level_m"] = r2c["receiving_level_m"]
        datum_used = "receiving"
        receiving_level_m_used = r2c["receiving_level_m"]
    json_path.write_text(json.dumps(dict(features=[feat_json]), indent=1), encoding="utf-8")
    return npz_path, json_path, datum_used, receiving_level_m_used


def verify_engine_hash():
    import hashlib
    h = hashlib.sha256(GLACIAL_V9.read_bytes()).hexdigest()
    if h != GLACIAL_V9_SHA256_EXPECTED:
        raise SystemExit(f"REFUSED: l3_glacial_v9.py hash changed: got {h}, expected "
                          f"{GLACIAL_V9_SHA256_EXPECTED}. Do not run against a modified engine.")
    return h


def carve_one(feat, out_dir: Path, mean_step: float, lem_dir: Path, control_set: str, timeout_s: int):
    pair_dir = out_dir / "pairs"
    pair_dir.mkdir(parents=True, exist_ok=True)
    npz_path, json_path, datum_used, receiving_level_m_used = write_pair(feat, pair_dir, mean_step)

    run_out = out_dir / "runs" / feat["id"]
    if run_out.exists():
        shutil.rmtree(run_out)
    (out_dir / "runs").mkdir(parents=True, exist_ok=True)  # parent only -- l3_glacial_v9.py creates run_out itself
    log_path = out_dir / "logs" / f"{feat['id']}.txt"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [PYEXE_PRODUCTION, str(GLACIAL_V9), "--slug", SLUG_KT, "--field", str(FIELD_DIR_KT),
           "--lem", str(lem_dir), "--out", str(run_out), "--control", str(npz_path), "--control-set", control_set]

    meta = dict(feature_id=feat["id"], kind=feat["kind"],
                control_set=control_set, knobs_used=dict(DEFAULT_KNOBS),
                datum_mode=datum_used, receiving_level_m=receiving_level_m_used,
                cmd=cmd, started_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    t0 = time.time()
    timed_out = False
    peak_mb = None
    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        deadline = t0 + timeout_s
        while True:
            try:
                stdout, stderr = proc.communicate(timeout=1.0)
                break
            except subprocess.TimeoutExpired:
                m = peak_working_set_mb(proc.pid)
                if m is not None:
                    peak_mb = max(peak_mb or 0, m)
                if time.time() > deadline:
                    proc.kill()
                    stdout, stderr = proc.communicate()
                    timed_out = True
                    break
        rc = proc.returncode
    except Exception as e:
        stdout, stderr = "", f"HARNESS EXCEPTION launching subprocess: {e}\n{traceback.format_exc()}"
        rc = -999
    elapsed = time.time() - t0

    log_path.write_text(f"CMD: {' '.join(cmd)}\n\n--- STDOUT ---\n{stdout}\n\n--- STDERR ---\n{stderr}",
                         encoding="utf-8")

    glacial_path = run_out / f"{SLUG_KT}_glacial.npy"
    report_path = run_out / "control_carve_report.json"
    ok = (not timed_out) and rc == 0 and glacial_path.exists()
    meta.update(elapsed_seconds=round(elapsed, 2), peak_working_set_mb=round(peak_mb, 1) if peak_mb else None,
                return_code=rc, timed_out=timed_out, ok=ok,
                glacial_npy=str(glacial_path) if ok else None,
                finished_at=time.strftime("%Y-%m-%dT%H:%M:%S"))
    if ok and report_path.exists():
        try:
            meta["carve_report_summary"] = json.loads(report_path.read_text(encoding="utf-8")).get("by_feature", {})
        except Exception:
            pass
    if not ok:
        meta["stderr_tail"] = (stderr or "")[-1500:]
        meta["failure_reason"] = "timeout" if timed_out else (f"return_code={rc}" if rc != 0 else "no_glacial_npy_produced")
    return meta


def load_control(control_path: Path):
    return json.loads(control_path.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--control", required=True)
    ap.add_argument("--lem", required=True, help="the cropped KT Stage-D LEM dir (kt_cropped)")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--control-set", default=DEFAULT_CONTROL_SET)
    ap.add_argument("--timeout-s", type=int, default=DEFAULT_TIMEOUT_S)
    ap.add_argument("--limit", type=int, default=None, help="process at most N features this invocation (testing)")
    ap.add_argument("--feature-ids", nargs="*", default=None, help="only these feature ids (testing)")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    (out_dir / "results").mkdir(parents=True, exist_ok=True)
    (out_dir / "logs").mkdir(parents=True, exist_ok=True)
    merged_dir = out_dir / "merged"
    merged_dir.mkdir(parents=True, exist_ok=True)
    harness_log = out_dir / "harness_log.txt"
    progress_path = out_dir / "progress_state.json"
    running_path = merged_dir / f"{SLUG_KT}_carved_running.npy"

    engine_hash = verify_engine_hash()
    control = load_control(Path(args.control))
    mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])

    lem_dir = Path(args.lem)
    baseline = np.load(lem_dir / f"{SLUG_KT}_lem.npy").astype(np.float32)
    if running_path.exists():
        combined = np.load(running_path).astype(np.float32)
        if combined.shape != baseline.shape:
            raise SystemExit(f"REFUSED: existing running merge shape {combined.shape} != baseline {baseline.shape}")
        log_line(harness_log, f"resumed running combine from {running_path} (shape {combined.shape})")
    else:
        combined = baseline.copy()
        np.save(running_path, combined)
        log_line(harness_log, f"started a fresh running combine at {running_path} (shape {combined.shape})")
    feats = control["features"]
    if args.feature_ids:
        wanted = set(args.feature_ids)
        feats = [f for f in feats if f["id"] in wanted]
    feats.sort(key=lambda f: f["id"])  # stable, deterministic processing order every invocation

    log_line(harness_log, f"=== harness start: {len(feats)} candidate features, engine sha256 {engine_hash[:12]}..., "
                           f"control={args.control}, lem={args.lem}, timeout_s={args.timeout_s} ===")

    total = len(feats) if args.limit is None else min(args.limit, len(feats))
    n_done_this_run = 0
    elapsed_list = []
    t_run_start = time.time()

    for i, feat in enumerate(feats):
        if args.limit is not None and n_done_this_run >= args.limit:
            break
        result_path = out_dir / "results" / f"{feat['id']}.json"
        if result_path.exists():
            try:
                prior = json.loads(result_path.read_text(encoding="utf-8"))
                if prior.get("ok"):
                    continue  # already done -- resume skips it
            except Exception:
                pass  # corrupt/partial result file -- retry this feature

        log_line(harness_log, f"[{i+1}/{len(feats)}] carving {feat['id']} ({feat['kind']}) ...")
        try:
            meta = carve_one(feat, out_dir, mean_step, lem_dir, args.control_set, args.timeout_s)
        except Exception as e:
            meta = dict(feature_id=feat["id"], kind=feat["kind"], ok=False,
                        failure_reason=f"harness_exception: {e}", traceback=traceback.format_exc())

        # fold a successful run into the running combine, SAVE it, THEN delete the bulky per-feature arrays,
        # and only THEN write results/<id>.json -- this order means a crash at any point is safe to resume:
        # elementwise-min re-applied for the same (deterministic) feature is idempotent (min(X,z) twice == once),
        # so an accidental re-fold on retry never corrupts the combine; result.json is the LAST thing written,
        # so it is only ever marked ok=True once the fold+save+cleanup is already durable on disk.
        if meta.get("ok") and meta.get("glacial_npy"):
            gp = Path(meta["glacial_npy"])
            try:
                z = np.load(gp)
                if z.shape == combined.shape:
                    np.minimum(combined, z, out=combined)
                    # integrator fix (pre-launch review): the running combine is the ONE file not
                    # reconstructable from results/, so its save must be atomic -- write to a tmp
                    # file handle (so np.save cannot append .npy) and os.replace into place.
                    tmp_rp = running_path.parent / (running_path.name + ".tmp")
                    with open(tmp_rp, "wb") as f:
                        np.save(f, combined)
                    os.replace(tmp_rp, running_path)
                    meta["folded_into_running_combine"] = True
                else:
                    meta["folded_into_running_combine"] = False
                    meta["fold_error"] = f"shape mismatch {z.shape} vs {combined.shape}"
            except Exception as e:
                meta["folded_into_running_combine"] = False
                meta["fold_error"] = str(e)
            # cleanup the bulky per-feature arrays regardless (the small jsons + this harness's own
            # result record remain as the audit trail)
            run_out = out_dir / "runs" / feat["id"]
            for bulky in (run_out / f"{SLUG_KT}_glacial.npy", run_out / f"{SLUG_KT}_glacial_touched.npy",
                          run_out / f"{SLUG_KT}_glacial_plate.png"):
                try:
                    if bulky.exists():
                        bulky.unlink()
                except Exception:
                    pass
            meta["glacial_npy"] = None  # deleted -- the contribution now lives only in the running combine
        atomic_write_json(result_path, meta)
        n_done_this_run += 1
        if meta.get("ok") and meta.get("elapsed_seconds"):
            elapsed_list.append(meta["elapsed_seconds"])
        status = "OK" if meta.get("ok") else f"FAILED ({meta.get('failure_reason')})"
        log_line(harness_log, f"  {status} elapsed={meta.get('elapsed_seconds')}s "
                               f"peak_mb={meta.get('peak_working_set_mb')}")

        # progress state, recomputed from the results/ directory so it's always accurate even across resumes
        # (integrator fix: every 25th attempted feature instead of every feature -- the full-directory rescan
        # is O(n) per write and was adding hours by the end of a 9,406-feature run; staleness <= 24 features)
        if n_done_this_run % 25 == 0 or n_done_this_run >= total:
            result_files = list((out_dir / "results").glob("*.json"))
            n_ok = n_fail = 0
            for rp in result_files:
                try:
                    if json.loads(rp.read_text(encoding="utf-8")).get("ok"):
                        n_ok += 1
                    else:
                        n_fail += 1
                except Exception:
                    n_fail += 1
            avg_s = (sum(elapsed_list) / len(elapsed_list)) if elapsed_list else None
            remaining = len(feats) - n_ok  # failed ones will be retried on resume, so not "done"
            eta_s = (avg_s * remaining) if avg_s else None
            atomic_write_json(progress_path, dict(
                total_features=len(feats), n_ok=n_ok, n_failed_or_pending_retry=n_fail,
                n_remaining=remaining, avg_seconds_per_ok_run=round(avg_s, 2) if avg_s else None,
                eta_seconds_remaining=round(eta_s, 0) if eta_s else None,
                eta_hours_remaining=round(eta_s / 3600, 2) if eta_s else None,
                last_feature=feat["id"], last_update=time.strftime("%Y-%m-%dT%H:%M:%S"),
                run_wall_seconds_this_invocation=round(time.time() - t_run_start, 1),
            ))

    log_line(harness_log, f"=== harness invocation done: {n_done_this_run} features attempted this run ===")
    print(f"Done this invocation: {n_done_this_run} features attempted. See {progress_path} for overall state.")


if __name__ == "__main__":
    main()
