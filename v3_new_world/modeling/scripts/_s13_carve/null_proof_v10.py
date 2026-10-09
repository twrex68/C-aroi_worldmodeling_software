"""Null proofs for l3_glacial_v10.py (see make_glacial_v10.py for the patch itself):
  (i)  an OLD-STYLE single-feature pair (the exact shape every one of the 9,406 completed per-feature KT runs
       used: per-KIND npz keys, one feature in the control json) -> v10 must produce BYTE-IDENTICAL z/touched
       arrays AND an identical control_carve_report.json to the installed, unmodified v9, same inputs.
  (ii) a NEW-STYLE (fid-prefixed) control with exactly ONE feature -> v10 must produce byte-identical output to
       the SAME feature run old-style (through v10 itself, since v9 cannot read fid-prefixed keys at all).
Uses the restored production Python explicitly, real JIT (R146).
"""
import json
import subprocess
import time
from pathlib import Path

import numpy as np

PROJECT = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding")
SCRIPTS = PROJECT / "v3_new_world" / "modeling" / "scripts"
RF = PROJECT / "v3_new_world" / "modeling" / "intermediates" / "rf1"
WORK = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\7a3d7531-f397-4655-8683-474bf2a60517\scratchpad\s13_ke_kt_work")
DELIV = WORK / "deliverables"
V10_DIR = WORK / "glacial_v10"
GLACIAL_V9 = SCRIPTS / "l3_glacial_v9.py"
GLACIAL_V10 = V10_DIR / "l3_glacial_v10.py"
PYEXE_PROD = r"C:\Users\Zakalwe\AppData\Local\Programs\Python\Python313\python.exe"
FIELD_DIR = RF / "uplift_field_20260927_v1_kal_torith"
LEM_DIR = WORK / "kt_cropped"
CONTROL_SET = "control_rcap=0.7;mono_max_extra_m=50"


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
    return ys, xs, frac


def feat_json_dict(feat):
    fj = {k: feat[k] for k in ("id", "kind", "stations", "floor_depth_m_below_local_upland") if k in feat}
    r2c = feat.get("r136_2c")
    if r2c is not None and "receiving_level_m" in r2c:
        fj["datum"] = "receiving"
        fj["receiving_level_m"] = r2c["receiving_level_m"]
    return fj


def write_old_style_pair(feat, mean_step, out_dir, tag):
    prefix = "trunk" if feat["kind"] == "trunk_valley" else "trib"
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac = densify_for_npz(poly, 0.3, mean_step)
    npz_path = out_dir / f"{tag}.npz"
    json_path = out_dir / f"{tag}.json"
    np.savez(npz_path, **{f"{prefix}_centre_y": ys, f"{prefix}_centre_x": xs, f"{prefix}_centre_frac": frac})
    json_path.write_text(json.dumps(dict(features=[feat_json_dict(feat)]), indent=1), encoding="utf-8")
    return npz_path, json_path


def write_new_style_pair(feat, mean_step, out_dir, tag):
    poly = np.array([[p["y"], p["x"]] for p in feat["centreline_native"]])
    ys, xs, frac = densify_for_npz(poly, 0.3, mean_step)
    fid = feat["id"]
    npz_path = out_dir / f"{tag}.npz"
    json_path = out_dir / f"{tag}.json"
    np.savez(npz_path, **{f"{fid}__centre_y": ys, f"{fid}__centre_x": xs, f"{fid}__centre_frac": frac})
    json_path.write_text(json.dumps(dict(features=[feat_json_dict(feat)]), indent=1), encoding="utf-8")
    return npz_path, json_path


def run_engine(script, npz_path, out_dir, label):
    if out_dir.exists():
        import shutil
        shutil.rmtree(out_dir)
    env = dict(__import__("os").environ)
    env["PYTHONPATH"] = str(SCRIPTS) + (";" + env["PYTHONPATH"] if "PYTHONPATH" in env else "")
    env["CEAROI_PROJECT"] = str(PROJECT)  # l3_glacial_v9/v10.py honours this override (line ~141) so a copy
                                           # run from outside scripts/ still resolves rf1/ correctly
    cmd = [PYEXE_PROD, str(script), "--slug", "kal_torith", "--field", str(FIELD_DIR), "--lem", str(LEM_DIR),
           "--out", str(out_dir), "--control", str(npz_path), "--control-set", CONTROL_SET]
    t0 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    elapsed = time.time() - t0
    print(f"  [{label}] rc={proc.returncode} elapsed={elapsed:.2f}s")
    if proc.returncode != 0:
        print("STDERR TAIL:", proc.stderr[-1500:])
    return dict(elapsed_s=round(elapsed, 2), rc=proc.returncode, out_dir=out_dir, out_dir_str=str(out_dir))


def compare(dir_a, dir_b, slug="kal_torith"):
    za_p, zb_p = dir_a / f"{slug}_glacial.npy", dir_b / f"{slug}_glacial.npy"
    ta_p, tb_p = dir_a / f"{slug}_glacial_touched.npy", dir_b / f"{slug}_glacial_touched.npy"
    ra_p, rb_p = dir_a / "control_carve_report.json", dir_b / "control_carve_report.json"
    out = {}
    if za_p.exists() and zb_p.exists():
        out["z_array_equal"] = bool(np.array_equal(np.load(za_p), np.load(zb_p)))
    else:
        out["z_array_equal"] = None
    if ta_p.exists() and tb_p.exists():
        out["touched_array_equal"] = bool(np.array_equal(np.load(ta_p), np.load(tb_p)))
    else:
        out["touched_array_equal"] = None
    if ra_p.exists() and rb_p.exists():
        ra = json.loads(ra_p.read_text(encoding="utf-8")); rb = json.loads(rb_p.read_text(encoding="utf-8"))
        for d in (ra, rb):
            d.pop("control_npz", None); d.pop("control_json", None)
        out["report_equal_excl_paths"] = (ra == rb)
    else:
        out["report_equal_excl_paths"] = None
    return out


def main():
    control = json.loads((DELIV / "control_KTF-b1_full_r141.json").read_text(encoding="utf-8"))
    mean_step = 0.5 * (control["mean_step_km"]["dy"] + control["mean_step_km"]["dx"])
    feat = next(f for f in control["features"] if f["id"] == "KT_trunk_3")

    pairs_dir = V10_DIR / "null_proof_pairs"
    pairs_dir.mkdir(exist_ok=True)
    results = {}

    # ---- (i): old-style pair through v9 vs through v10 ----
    npz_old, json_old = write_old_style_pair(feat, mean_step, pairs_dir, "i_oldstyle")
    print("Check (i): old-style pair, v9 vs v10")
    r_v9 = run_engine(GLACIAL_V9, npz_old, V10_DIR / "out_i_v9", "v9/old-style")
    r_v10_old = run_engine(GLACIAL_V10, npz_old, V10_DIR / "out_i_v10", "v10/old-style")
    cmp_i = compare(r_v9["out_dir"], r_v10_old["out_dir"])
    results["check_i_oldstyle_v9_vs_v10"] = dict(v9=r_v9, v10=r_v10_old, comparison=cmp_i,
                                                   pass_=all(cmp_i.get(k) for k in
                                                             ("z_array_equal", "touched_array_equal", "report_equal_excl_paths")))
    print("  check (i):", "PASS" if results["check_i_oldstyle_v9_vs_v10"]["pass_"] else "FAIL", cmp_i)

    # ---- (ii): new-style (fid-prefixed), single feature, through v10 vs the old-style v10 run above ----
    npz_new, json_new = write_new_style_pair(feat, mean_step, pairs_dir, "ii_newstyle")
    print("Check (ii): new-style (fid-prefixed) pair through v10, vs old-style through v10")
    r_v10_new = run_engine(GLACIAL_V10, npz_new, V10_DIR / "out_ii_v10new", "v10/new-style")
    cmp_ii = compare(r_v10_old["out_dir"], r_v10_new["out_dir"])
    results["check_ii_newstyle_vs_oldstyle_both_v10"] = dict(v10_old=r_v10_old, v10_new=r_v10_new, comparison=cmp_ii,
                                                               pass_=all(cmp_ii.get(k) for k in
                                                                         ("z_array_equal", "touched_array_equal", "report_equal_excl_paths")))
    print("  check (ii):", "PASS" if results["check_ii_newstyle_vs_oldstyle_both_v10"]["pass_"] else "FAIL", cmp_ii)

    # ---- (iii) bonus: the REFUSAL path -- two same-kind features, neither fid-keyed, must SystemExit ----
    feat2 = next(f for f in control["features"] if f["id"] == "KT_trunk_4")
    multi_json = pairs_dir / "iii_refusal.json"
    multi_npz = pairs_dir / "iii_refusal.npz"
    # deliberately reuse the SAME old-style npz (only trunk_centre_* keys) but list BOTH trunks in the control json
    import shutil
    shutil.copy(npz_old, multi_npz)
    multi_json.write_text(json.dumps(dict(features=[feat_json_dict(feat), feat_json_dict(feat2)]), indent=1), encoding="utf-8")
    r_refusal = run_engine(GLACIAL_V10, multi_npz, V10_DIR / "out_iii_refusal", "v10/refusal-path")
    refused = (r_refusal["rc"] != 0)
    results["check_iii_refusal_path"] = dict(return_code=r_refusal["rc"], refused_as_expected=refused)
    print("  check (iii) refusal path:", "PASS (refused)" if refused else "FAIL (did not refuse!)")

    overall = (results["check_i_oldstyle_v9_vs_v10"]["pass_"] and
               results["check_ii_newstyle_vs_oldstyle_both_v10"]["pass_"] and refused)
    results["overall"] = "PASS" if overall else "FAIL"
    (V10_DIR / "NULL_PROOF_V10_RESULT.json").write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
    print("\nOVERALL:", results["overall"])


if __name__ == "__main__":
    main()
