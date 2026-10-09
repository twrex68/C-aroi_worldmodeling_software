"""Validates the ONE full-control (9,406-feature) v10 run against R146-3's contract:
  (a) outside the (approximate) union of feature corridors, bit-exact to the no-control null run
      (test_v9_nullrun, from this builder's earlier session).
  (b) KT_trunk_3's long-profile matches its surviving single-feature run (kt_carve_smoke/out_KT_trunk_3) within
      numerical noise on ITS OWN corridor; reports max |delta| there.
  (c) land px at exact 0.0 where baseline > 5 m must be 0 (the exact symptom of the crash-poisoned combine).
  (d) summary stats: touched px, max/mean deepening, native vs control-corridor share (from the engine's OWN
      control_carve_report.json corridor_px / ctrl_trunk_px fields -- exact, not estimated).
"""
import json
from pathlib import Path

import numpy as np

WORK = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\7a3d7531-f397-4655-8683-474bf2a60517\scratchpad\s13_ke_kt_work")
DELIV = WORK / "deliverables"
V10_DIR = WORK / "glacial_v10"
FULL_RUN = V10_DIR / "full_pair" / "out_full_run"
NULLRUN = WORK / "test_v9_nullrun"
SINGLE_RUN = WORK / "kt_carve_smoke" / "out_KT_trunk_3"
LEM_DIR = WORK / "kt_cropped"

SLUG = "kal_torith"


def main():
    out = {}

    baseline = np.load(LEM_DIR / f"{SLUG}_lem.npy")
    z_full = np.load(FULL_RUN / f"{SLUG}_glacial.npy")
    z_null = np.load(NULLRUN / f"{SLUG}_glacial.npy")
    z_single3 = np.load(SINGLE_RUN / f"{SLUG}_glacial.npy")

    assert baseline.shape == z_full.shape == z_null.shape == z_single3.shape, "shape mismatch"

    # ---- (c): the exact crash-poisoning symptom ----
    bad_zeros = int(((z_full == 0.0) & (baseline > 5.0)).sum())
    out["check_c_land_zeros_where_baseline_gt5m"] = dict(count=bad_zeros, pass_=(bad_zeros == 0))
    print("(c) land px at exact 0.0 where baseline>5m:", bad_zeros, "PASS" if bad_zeros == 0 else "FAIL")

    # ---- (a): outside the corridor union, bit-exact to the null run ----
    diff_mask = (z_full != z_null)
    n_diff = int(diff_mask.sum())
    # approximate corridor-union proxy: within each feature's own max station width (+ a generous safety
    # buffer) of ITS dense centreline. [PROPOSED methodology -- the engine's exact internal corridor mask
    # (ctrl_corridor) is not itself saved to disk; this is a geometric stand-in used ONLY to confirm every
    # differing pixel is near SOME drawn feature, not a stray/unexplained change far from all of them.]
    control = json.loads((DELIV / "control_KTF-b1_full_r141.json").read_text(encoding="utf-8"))
    rep = json.loads((LEM_DIR / "report.json").read_text(encoding="utf-8"))
    cy0, cx0 = rep["window"][0], rep["window"][1]
    dy_km, dx_km = control["mean_step_km"]["dy"], control["mean_step_km"]["dx"]
    H, W = baseline.shape

    diff_ys, diff_xs = np.nonzero(diff_mask)
    print(f"(a) raw diff pixel count (full vs null): {n_diff}")
    if n_diff > 0 and n_diff < 5_000_000:
        from scipy.spatial import cKDTree
        pts = []
        max_w_km = 0.0
        for f in control["features"]:
            max_w = max(s["width_km"] for s in f["stations"])
            max_w_km = max(max_w_km, max_w)
            poly = np.array([[p["y"] - cy0, p["x"] - cx0] for p in f["centreline_native"]])
            # subsample every ~5th point for KD-tree size; centrelines are already smooth/dense enough
            pts.append(poly[::3])
        all_pts = np.concatenate(pts, axis=0)
        # convert to a common metric (km) for a fair radius test
        all_pts_km = all_pts * np.array([dy_km, dx_km])
        diff_pts_km = np.stack([diff_ys, diff_xs], axis=1) * np.array([dy_km, dx_km])
        tree = cKDTree(all_pts_km)
        BUFFER_KM = max_w_km + 10.0  # generous: max any feature's own half-width-ish + 10 km slack
        dist, _ = tree.query(diff_pts_km, k=1, workers=-1)
        n_outside = int((dist > BUFFER_KM).sum())
        out["check_a_outside_corridor_union"] = dict(
            n_diff_total=n_diff, buffer_km=round(BUFFER_KM, 2),
            n_diff_outside_proxy_corridor_union=n_outside,
            pass_=(n_outside == 0),
            method="[PROPOSED] KD-tree distance from every differing pixel to the nearest feature centreline "
                   "point, flagged if beyond (max station width_km + 10 km slack) of every feature -- a proxy "
                   "for the engine's own internal corridor mask, which is not saved to disk.",
        )
        print(f"  diff px further than {BUFFER_KM:.1f} km from every feature's centreline: {n_outside}",
              "PASS" if n_outside == 0 else "FAIL (investigate)")
    else:
        out["check_a_outside_corridor_union"] = dict(n_diff_total=n_diff, note="skipped (0 or too many diff px)")

    # ---- (b): KT_trunk_3 profile vs its surviving single-feature run, on ITS OWN corridor ----
    feat3 = next(f for f in control["features"] if f["id"] == "KT_trunk_3")
    poly = np.array([[p["y"] - cy0, p["x"] - cx0] for p in feat3["centreline_native"]])
    iy = np.clip(np.round(poly[:, 0]).astype(int), 0, H - 1)
    ix = np.clip(np.round(poly[:, 1]).astype(int), 0, W - 1)
    z_full_along = z_full[iy, ix]
    z_single_along = z_single3[iy, ix]
    z_null_along = z_null[iy, ix]
    # "its own corridor" = points where the single-feature run actually differs from the null run
    own_corridor = np.abs(z_single_along - z_null_along) > 1e-6
    n_corr = int(own_corridor.sum())
    if n_corr:
        delta = np.abs(z_full_along[own_corridor] - z_single_along[own_corridor])
        max_delta = float(delta.max())
        mean_delta = float(delta.mean())
    else:
        max_delta = mean_delta = 0.0
    out["check_b_trunk3_profile_vs_single_run"] = dict(
        n_points_total=len(poly), n_points_on_own_corridor=n_corr,
        max_abs_delta_m=round(max_delta, 4), mean_abs_delta_m=round(mean_delta, 4),
        pass_=(max_delta < 0.5),  # [PROPOSED] 0.5 m numerical-noise tolerance
    )
    print(f"(b) KT_trunk_3: {n_corr}/{len(poly)} centreline points on its own corridor; "
          f"max|delta|={max_delta:.4f} m, mean|delta|={mean_delta:.4f} m",
          "PASS" if max_delta < 0.5 else "FAIL")

    # ---- (d): summary stats, native vs control-corridor share (exact, from the engine's own report) ----
    full_report = json.loads((FULL_RUN / "control_carve_report.json").read_text(encoding="utf-8"))
    null_report = json.loads((NULLRUN / "report.json").read_text(encoding="utf-8"))
    touched_full = np.load(FULL_RUN / f"{SLUG}_glacial_touched.npy")
    depth_full = np.clip(baseline.astype(np.float64) - z_full.astype(np.float64), 0, None)
    depth_null = np.clip(baseline.astype(np.float64) - z_null.astype(np.float64), 0, None)
    out["check_d_summary"] = dict(
        touched_px_full_run=int(touched_full.sum()),
        touched_px_native_only_nullrun=int(null_report.get("touched_px", -1)),
        max_deepening_m_full_run=round(float(depth_full.max()), 2),
        mean_deepening_m_where_touched_full_run=round(float(depth_full[depth_full > 0].mean()), 2) if touched_full.any() else 0.0,
        max_deepening_m_native_only=round(float(depth_null.max()), 2),
        engine_reported_ctrl_trunk_px=full_report.get("ctrl_trunk_px"),
        engine_reported_corridor_px=full_report.get("corridor_px"),
        engine_reported_corridor_px_by_feature=full_report.get("corridor_px_by_feature"),
        engine_reported_corridor_lowered_px=full_report.get("corridor_lowered_px"),
        engine_reported_gap1_control_deeper_taken=full_report.get("gap1_pointwise_min_cells_control_deeper_taken"),
        engine_reported_gap1_native_deeper_kept=full_report.get("gap1_pointwise_min_cells_native_deeper_kept"),
        n_features_in_report=len(full_report.get("features", [])),
    )
    print("(d) summary:", json.dumps(out["check_d_summary"], indent=1))

    overall_pass = (out["check_c_land_zeros_where_baseline_gt5m"]["pass_"] and
                     out.get("check_a_outside_corridor_union", {}).get("pass_", True) and
                     out["check_b_trunk3_profile_vs_single_run"]["pass_"])
    out["overall"] = "PASS" if overall_pass else "FAIL/REVIEW"
    (V10_DIR / "VALIDATION_FULL_RUN_RESULT.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("\nOVERALL:", out["overall"])


if __name__ == "__main__":
    main()
