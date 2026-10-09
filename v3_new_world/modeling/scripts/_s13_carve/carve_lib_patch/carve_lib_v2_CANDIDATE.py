"""builder_RET STEP 4 -- carve preview orchestration through the INSTALLED, UNMODIFIED l3_glacial_v7.py (sha256
de8cd11c... verified against ws_common.py's recorded hash), one run per feature, combined by elementwise MIN --
same method and same reason as builder_W2/run_carves.py's own docstring explains (v7's --control contract reads
exactly one trunk_valley OR one tributary_valley centreline per npz, keyed by KIND not by feature id).

BASELINE CHOICE PER DISTRICT (read-only against each district's own mountain_lem_*/report.json):
  ET -> builder_P1/outD_b (the medium-chain Stage D window the brief names directly; field
        rf1/uplift_field_20261003_m1_ela_tarem, window y0=6556,x0=2365,h=1297,w=1968).
  KE -> rf1/mountain_lem_20261001_r2_kethara (matches the r2_kethara lineage of the F80 final candidate), field
        rf1/uplift_field_20261001_r2_kethara; FULL SHEET (report.json window = [0,0,8192,8156]).
  AU -> rf1/mountain_lem_20260929_r1_arisca_ulthwain (the only Stage-D LEM output for this sheet; its own
        report.json confirms field=uplift_field_20260927_v1_arisca_ulthwain, i.e. a correctly paired set despite
        the r1/v1 naming mismatch); FULL SHEET (report.json window = [0,0,4722,8192]).
The brief named KE/AU's F80 FINAL candidates (drainage_integrity_*) as the baseline; those are POST Stage-D (glacial
+ plains + hydrology-integrity + sea-cliff-collapse + spike-grade) arrays with no report.json/lem_domain.npy, so
they cannot be passed to l3_glacial_v7.py's --lem contract at all (confirmed: that dir holds only
*_elev_integrity.npy + basin/cut/fill arrays). The Stage-D LEM each final candidate is actually BUILT FROM is used
instead, by the same substitution principle builder_W2/run_carves.py already established for ET (a 'real Stage D
baseline', not literally the window-matched final array). FLAGGED in the report, not forced.

--- R140-5 / S13 continuation (2026-10-06) CANDIDATE PATCH, builder cearoi-builder-sonnet5 ---
write_pair() gains ONE additive change: when a feature's control json carries an r136_2c block with a
"receiving_level_m" key (R136-2's absolute-datum contract, wired into control_KEF/KTF-b1_full_* by the R140/R141/
R145 round), the exported per-feature control json also carries "datum":"receiving" and the same
"receiving_level_m" -- these are the exact keys l3_glacial_v8.py/l3_glacial_v9.py's --control contract reads
(see their own docstrings: a feature with no "datum" key, or "datum":"design", is UNCHANGED from v7). Without
this, v9's receiving-datum mode (the whole point of the v7->v8->v9 migration, R136-2) never actually reaches the
engine through this orchestration layer -- carve_lib.py's write_pair previously forwarded only
id/kind/stations/floor_depth_m_below_local_upland, silently dropping it. A feature with no r136_2c block, or an
r136_2c block with no receiving_level_m key, is emitted BYTE-IDENTICAL to the original (see
null_proof.py / NULL_PROOF_RESULT.json in this same folder for the proof, including a real through-the-engine
comparison once numba was restored, R146).
"""
import json
import sys
from pathlib import Path

import numpy as np

RET = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET")
PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
MOD = PROJECT / "v3_new_world" / "modeling"
SCRIPTS = MOD / "scripts"
RF = MOD / "intermediates" / "rf1"
GLACIAL_V7 = SCRIPTS / "l3_glacial_v7.py"
GLACIAL_V7_SHA256 = "de8cd11c1315cb6d2907058aad660be202696ec4d518858eccc1f5cc0d521584"

sys.path.insert(0, str(RET / "code"))
import ws_run

DISTRICT_BASELINE = {
    "ET": dict(slug="ela_tarem",
               lem_dir=Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_P1\outD_b"),
               field_dir=RF / "uplift_field_20261003_m1_ela_tarem"),
    "KE": dict(slug="kethara",
               lem_dir=RF / "mountain_lem_20261001_r2_kethara",
               field_dir=RF / "uplift_field_20261001_r2_kethara"),
    "LP": dict(slug="lp",
               lem_dir=RET / "cropped_lem" / "lp_cropped",
               field_dir=RF / "uplift_field_20260927_v2_lp"),
    "KT": dict(slug="kal_torith",
               lem_dir=RET / "cropped_lem" / "kt_cropped",
               field_dir=RF / "uplift_field_20260927_v1_kal_torith"),
    "AU-F1": dict(slug="arisca_ulthwain",
                  lem_dir=RF / "mountain_lem_20260929_r1_arisca_ulthwain",
                  field_dir=RF / "uplift_field_20260927_v1_arisca_ulthwain"),
}
DISTRICT_BASELINE["AU-F2"] = DISTRICT_BASELINE["AU-F1"]
DISTRICT_BASELINE["AU-F3"] = DISTRICT_BASELINE["AU-F1"]


def verify_installed_script():
    import hashlib
    h = hashlib.sha256(GLACIAL_V7.read_bytes()).hexdigest()
    if h != GLACIAL_V7_SHA256:
        raise AssertionError(f"l3_glacial_v7.py hash changed: got {h}, expected {GLACIAL_V7_SHA256}")
    return h


def densify_for_npz(poly, step_km, mean_step):
    """poly: Nx2 native-global (y,x) array. Dense-samples at ~step_km spacing (isotropic mean-step approximation,
    same simplification control_lib.py uses elsewhere in this workspace) -> (y,x,frac) dense arrays."""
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


def write_pair(feat, run_dir, mean_step):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=mean_step)
    npz_path = run_dir / f"{feat['id']}.npz"
    json_path = run_dir / f"{feat['id']}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": ys, f"{prefix}_centre_x": xs, f"{prefix}_centre_frac": frac})
    feat_json = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
    # --- R140-5 candidate addition (ADDITIVE ONLY) ---
    r2c = feat.get("r136_2c")
    if r2c is not None and "receiving_level_m" in r2c:
        feat_json["datum"] = "receiving"
        feat_json["receiving_level_m"] = r2c["receiving_level_m"]
    # --- end addition ---
    mini = dict(features=[feat_json])
    json_path.write_text(json.dumps(mini, indent=1), encoding="utf-8")
    return npz_path, json_path


def run_one(feat, district, run_dir, mean_step, control_set="control_rcap=0.7;mono_max_extra_m=50"):
    base = DISTRICT_BASELINE[district]
    slug = base["slug"]
    npz_path, json_path = write_pair(feat, run_dir, mean_step=mean_step)
    out_dir = run_dir / f"out_{feat['id']}"
    if out_dir.exists():
        import shutil
        shutil.rmtree(out_dir)
    cmd = ["python", str(GLACIAL_V7), "--slug", slug, "--field", str(base["field_dir"]), "--lem", str(base["lem_dir"]),
           "--out", str(out_dir), "--control", str(npz_path), "--control-set", control_set]
    log_path = run_dir / f"log_{feat['id']}.txt"
    meta = ws_run.run_timed(cmd, log_path)
    meta["feature_id"] = feat["id"]; meta["kind"] = feat["kind"]; meta["district"] = district
    report_path = out_dir / "control_carve_report.json"
    glacial_path = out_dir / f"{slug}_glacial.npy"
    ok = meta["return_code"] == 0 and glacial_path.exists()
    meta["ok"] = ok
    if ok and report_path.exists():
        meta["carve_report"] = json.loads(report_path.read_text(encoding="utf-8"))
    elif not ok:
        meta["log_tail"] = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
    return meta, (glacial_path if ok else None)
