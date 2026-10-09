"""Null proof for the carve_lib.py write_pair() candidate patch (see carve_lib_diff.patch in this folder):
a feature WITHOUT the new fields (no r136_2c block, or an r136_2c block with no receiving_level_m) must produce
BYTE-IDENTICAL control inputs AND byte-identical engine outputs to the unextended (archived) code.

Two independent checks:
  A) KE_trunk_1 (a REAL feature from the pristine control_KEF-b1_full.json that has never had an r136_2c block --
     KE's R136 uniformity pass has not run yet) -- proves the ORIGINAL-vs-CANDIDATE write_pair() produce
     byte-identical .npz/.json for a feature that genuinely lacks the new keys.
  B) KT_trunk_3 (the SAME feature used in the shim smoke test), with its r136_2c block stripped to simulate
     "no new fields" -- proves it end-to-end: identical control inputs -> run BOTH through the real, restored,
     unmodified l3_glacial_v9.py (production Python, real JIT, R146) -> byte-identical glacial.npy arrays
     (np.array_equal) and identical control_carve_report.json (except the embedded file-path strings).

Uses the PRODUCTION python explicitly (C:\\Users\\Zakalwe\\AppData\\Local\\Programs\\Python\\Python313\\python.exe)
for every engine subprocess call, per R146 / the coordinator's instruction.
"""
import json
import hashlib
import subprocess
import time
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
RF = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
WORK = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\7a3d7531-f397-4655-8683-474bf2a60517\scratchpad\s13_ke_kt_work")
DELIV = WORK / "deliverables"
PATCH_DIR = WORK / "carve_lib_patch"
PYEXE_PROD = r"C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe"
GLACIAL_V9 = SCRIPTS / "l3_glacial_v9.py"


# ---- the two write_pair implementations, inlined (archived behaviour vs candidate behaviour) ----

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


def write_pair_ORIGINAL(feat, run_dir, mean_step, tag):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=mean_step)
    npz_path = run_dir / f"{feat['id']}_{tag}.npz"
    json_path = run_dir / f"{feat['id']}_{tag}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": ys, f"{prefix}_centre_x": xs, f"{prefix}_centre_frac": frac})
    mini = dict(features=[{k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}])
    json_path.write_text(json.dumps(mini, indent=1), encoding="utf-8")
    return npz_path, json_path


def write_pair_CANDIDATE(feat, run_dir, mean_step, tag):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac, total = densify_for_npz(poly, step_km=0.3, mean_step=mean_step)
    npz_path = run_dir / f"{feat['id']}_{tag}.npz"
    json_path = run_dir / f"{feat['id']}_{tag}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": ys, f"{prefix}_centre_x": xs, f"{prefix}_centre_frac": frac})
    feat_json = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
    r2c = feat.get("r136_2c")
    if r2c is not None and "receiving_level_m" in r2c:
        feat_json["datum"] = "receiving"
        feat_json["receiving_level_m"] = r2c["receiving_level_m"]
    mini = dict(features=[feat_json])
    json_path.write_text(json.dumps(mini, indent=1), encoding="utf-8")
    return npz_path, json_path


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run_v9(control_npz, out_dir, field_dir, lem_dir, slug, control_set="control_rcap=0.7;mono_max_extra_m=50"):
    if out_dir.exists():
        import shutil
        shutil.rmtree(out_dir)
    cmd = [PYEXE_PROD, str(GLACIAL_V9), "--slug", slug, "--field", str(field_dir), "--lem", str(lem_dir),
           "--out", str(out_dir), "--control", str(control_npz), "--control-set", control_set]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    elapsed = time.time() - t0
    return dict(elapsed_s=round(elapsed, 2), return_code=proc.returncode,
                stdout_tail=proc.stdout[-1500:], stderr_tail=proc.stderr[-1500:], out_dir=str(out_dir))


def main():
    results = {}
    run_dir = WORK / "null_proof_run"
    run_dir.mkdir(exist_ok=True)

    # ---- Check A: KE_trunk_1, real feature, naturally has no r136_2c ----
    ke_control = json.loads((DELIV / "control_KEF-b1_full_PRISTINE_BACKUP.json").read_text(encoding="utf-8"))
    ke_step = 0.5 * (ke_control["mean_step_km"]["dy"] + ke_control["mean_step_km"]["dx"])
    ke_feat = next(f for f in ke_control["features"] if f["id"] == "KE_trunk_1")
    assert "r136_2c" not in ke_feat, "KE_trunk_1 unexpectedly has r136_2c -- pick a different no-datum feature"

    npzA_o, jsonA_o = write_pair_ORIGINAL(ke_feat, run_dir, ke_step, "A_original")
    npzA_c, jsonA_c = write_pair_CANDIDATE(ke_feat, run_dir, ke_step, "A_candidate")
    checkA = dict(
        feature="KE_trunk_1 (real, no r136_2c)",
        npz_sha_original=sha256(npzA_o), npz_sha_candidate=sha256(npzA_c),
        npz_identical=sha256(npzA_o) == sha256(npzA_c),
        json_original=json.loads(jsonA_o.read_text(encoding="utf-8")),
        json_candidate=json.loads(jsonA_c.read_text(encoding="utf-8")),
    )
    checkA["json_identical"] = checkA["json_original"] == checkA["json_candidate"]
    results["check_A_inputs_only"] = checkA
    print("Check A (KE_trunk_1 inputs):", "PASS" if checkA["npz_identical"] and checkA["json_identical"] else "FAIL")

    # ---- Check B: KT_trunk_3 with r136_2c stripped -- full through-the-engine comparison ----
    kt_control = json.loads((DELIV / "control_KTF-b1_full_r141.json").read_text(encoding="utf-8"))
    kt_step = 0.5 * (kt_control["mean_step_km"]["dy"] + kt_control["mean_step_km"]["dx"])
    kt_feat_full = next(f for f in kt_control["features"] if f["id"] == "KT_trunk_3")
    assert "receiving_level_m" in kt_feat_full["r136_2c"], "KT_trunk_3 should have receiving_level_m post-R145"
    kt_feat_stripped = {k: v for k, v in kt_feat_full.items() if k != "r136_2c"}
    assert "r136_2c" not in kt_feat_stripped

    npzB_o, jsonB_o = write_pair_ORIGINAL(kt_feat_stripped, run_dir, kt_step, "B_original")
    npzB_c, jsonB_c = write_pair_CANDIDATE(kt_feat_stripped, run_dir, kt_step, "B_candidate")
    inputs_identical = sha256(npzB_o) == sha256(npzB_c) and \
        json.loads(jsonB_o.read_text(encoding="utf-8")) == json.loads(jsonB_c.read_text(encoding="utf-8"))
    print("Check B inputs (KT_trunk_3, r136_2c stripped):", "IDENTICAL" if inputs_identical else "DIFFERENT")

    field_dir = RF / "uplift_field_20260927_v1_kal_torith"
    lem_dir = WORK / "kt_cropped"
    outB_o = run_dir / "out_B_original"
    outB_c = run_dir / "out_B_candidate"
    print("running ORIGINAL-path engine call (production python, real JIT)...")
    rB_o = run_v9(npzB_o, outB_o, field_dir, lem_dir, "kal_torith")
    print(" ", rB_o["elapsed_s"], "s, rc=", rB_o["return_code"])
    print("running CANDIDATE-path engine call (production python, real JIT)...")
    rB_c = run_v9(npzB_c, outB_c, field_dir, lem_dir, "kal_torith")
    print(" ", rB_c["elapsed_s"], "s, rc=", rB_c["return_code"])

    glacial_o = outB_o / "kal_torith_glacial.npy"
    glacial_c = outB_c / "kal_torith_glacial.npy"
    arrays_equal = None
    if glacial_o.exists() and glacial_c.exists():
        za = np.load(glacial_o); zb = np.load(glacial_c)
        arrays_equal = bool(np.array_equal(za, zb))
    report_o_path = outB_o / "control_carve_report.json"
    report_c_path = outB_c / "control_carve_report.json"
    reports_equal = None
    if report_o_path.exists() and report_c_path.exists():
        ro = json.loads(report_o_path.read_text(encoding="utf-8"))
        rc = json.loads(report_c_path.read_text(encoding="utf-8"))
        for d in (ro, rc):
            d.pop("control_npz", None); d.pop("control_json", None)
        reports_equal = ro == rc

    checkB = dict(
        feature="KT_trunk_3 (r136_2c stripped to simulate no-new-fields)",
        inputs_identical=inputs_identical,
        original_run=rB_o, candidate_run=rB_c,
        glacial_npy_array_equal=arrays_equal,
        control_carve_report_equal_excl_paths=reports_equal,
    )
    results["check_B_full_engine_comparison"] = checkB
    pass_b = inputs_identical and (arrays_equal is True) and (reports_equal is True)
    print("Check B (full, through l3_glacial_v9.py):", "PASS" if pass_b else "FAIL/INCOMPLETE")

    results["overall_null_proof"] = "PASS" if (checkA["npz_identical"] and checkA["json_identical"] and pass_b) else "FAIL"
    (PATCH_DIR / "NULL_PROOF_RESULT.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    print("\nOVERALL:", results["overall_null_proof"])
    print("wrote", PATCH_DIR / "NULL_PROOF_RESULT.json")


if __name__ == "__main__":
    main()
