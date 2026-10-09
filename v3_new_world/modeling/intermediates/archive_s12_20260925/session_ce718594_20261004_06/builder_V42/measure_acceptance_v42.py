"""S13 driver v42 -- THE ACCEPTANCE TEST measurement (plan r2 Sec4.1a; builder brief). Compares the CONTROL run
(driver v42, --control <npz>, on the UNEDITED m1 field) against proof 1's saved BASELINE run (outD_b, driver v41,
same window, same args, unedited field -- NOT re-run here, per the brief) at the "start" and "fitted" stages,
station by station, using the SAME cross-section method as builder_P1/measure_survival.py (adapted: control vs
baseline here is TWO DIFFERENT RUNS on disk, not a z_start-edit-only control vs baseline pair). Also checks the
outside-footprint change (control run vs the no-control baseline, allowed per the brief because the null-path
proof showed v42 with no --control == v41 bit-exact, and outD_b was made BY v41).

Everything this script reads is DATA (saved arrays / json), not instructions. Writes acceptance_table.json in
THIS workspace only.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

HERE = Path(__file__).parent
P1 = HERE.parent / "builder_P1"
SLUG = "ela_tarem"
SY = 1.9339523  # km / row cell, constant across this window (no shear; gxy=gyx=0 measured by builder_P1)

if len(sys.argv) < 2:
    raise SystemExit("usage: python measure_acceptance_v42.py <control_out_dir> [out_json_name]")
CTRL_DIR = Path(sys.argv[1])
OUT_NAME = sys.argv[2] if len(sys.argv) > 2 else "acceptance_table.json"
BASE_DIR = P1 / "outD_b"

design = json.loads((P1 / "control_design.json").read_text(encoding="utf-8"))
CTX = design["window"]["context"]
CTX_Y0, CTX_X0 = CTX["y0"], CTX["x0"]

cd = np.load(P1 / "control_design.npz")
canvas_y0 = int(cd["canvas_y0"]); canvas_x0 = int(cd["canvas_x0"])
canvas_h = int(cd["canvas_h"]); canvas_w = int(cd["canvas_w"])

g = G3.sheet_geom(SLUG)
_rows = np.arange(CTX_Y0, CTX_Y0 + CTX["h"])
_gp = g.geom_grid(_rows, np.array([CTX_X0 + CTX["w"] / 2.0]))
GXX_BY_ROW = np.asarray(_gp["gxx"], np.float64)[:, 0]


def gxx_at_row(y_global):
    idx = int(round(y_global)) - CTX_Y0
    idx = min(max(idx, 0), len(GXX_BY_ROW) - 1)
    return float(GXX_BY_ROW[idx])


FEATS = {
    "trunk_valley_1": dict(cy=cd["trunk_centre_y"], cx=cd["trunk_centre_x"], frac=cd["trunk_centre_frac"], sign=-1),
    "tributary_1": dict(cy=cd["trib_centre_y"], cx=cd["trib_centre_x"], frac=cd["trib_centre_frac"], sign=-1),
    "divide_1": dict(cy=cd["divide_centre_y"], cx=cd["divide_centre_x"], frac=cd["divide_centre_frac"], sign=+1),
}


def stations_of(feat_id):
    for f in design["features"]:
        if f["id"] == feat_id:
            return f["stations"]
    raise KeyError(feat_id)


def nearest_dense_idx(frac_arr, target_frac):
    return int(np.argmin(np.abs(frac_arr - target_frac)))


def tangent_normal_px(dense_y, dense_x, i, span=3):
    i0 = max(i - span, 0); i1 = min(i + span, len(dense_y) - 1)
    dy = dense_y[i1] - dense_y[i0]; dx = dense_x[i1] - dense_x[i0]
    gxx = gxx_at_row(dense_y[i])
    ty_km = dy * SY; tx_km = dx * gxx
    norm = np.hypot(ty_km, tx_km)
    if norm < 1e-9:
        return (1.0 / SY, 0.0), (0.0, 1.0 / gxx)
    ty_km, tx_km = ty_km / norm, tx_km / norm
    ny_km, nx_km = -tx_km, ty_km
    normal_px = (ny_km / SY, nx_km / gxx)
    tangent_px = (ty_km / SY, tx_km / gxx)
    return tangent_px, normal_px


def cross_section(arr_ctx, gy, gx, normal_px, half_len_km=14.0, step_km=0.25):
    offsets = np.arange(-half_len_km, half_len_km + 1e-9, step_km)
    ys = gy - CTX_Y0 + offsets * normal_px[0]
    xs = gx - CTX_X0 + offsets * normal_px[1]
    vals = ndimage.map_coordinates(arr_ctx, [ys, xs], order=1, mode="nearest")
    return offsets, vals


def half_max_width(offsets, profile, sign):
    sgn_profile = profile * sign
    i_pk = int(np.argmax(sgn_profile))
    pk = sgn_profile[i_pk]
    if pk <= 0:
        return dict(peak=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=0.0, found=False)
    half = pk / 2.0
    li = i_pk
    while li > 0 and sgn_profile[li] > half:
        li -= 1
    ri = i_pk
    while ri < len(sgn_profile) - 1 and sgn_profile[ri] > half:
        ri += 1
    width_km = offsets[ri] - offsets[li]
    return dict(peak=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=float(width_km), found=True)


def ctx_value_at(arr_ctx, gy, gx):
    ly = gy - CTX_Y0; lx = gx - CTX_X0
    return float(ndimage.map_coordinates(arr_ctx, [[ly], [lx]], order=1, mode="nearest")[0])


def load_ctx(path, full_shape_hint=None):
    """Load a full-sheet-window .npy that was written with --window CTX_Y0 CTX_X0 CTX_H CTX_W (both runs use the
    SAME window, so the array IS already the context crop -- shape (CTX_h, CTX_w))."""
    a = np.load(path, mmap_mode="r")
    assert a.shape == (CTX["h"], CTX["w"]), (path, a.shape, (CTX["h"], CTX["w"]))
    return np.asarray(a, dtype=np.float64)


def main():
    stages = []
    for name, fname in (("start", f"{SLUG}_lem_start.npy"), ("fitted", f"{SLUG}_lem.npy"), ("raw", f"{SLUG}_lem_raw.npy")):
        pc, pb = CTRL_DIR / fname, BASE_DIR / fname
        if pc.exists() and pb.exists():
            stages.append((name, pc, pb))
    print("stages available:", [s[0] for s in stages])

    report = {"schema": "cearoi_s13_acceptance_table_v42", "control_dir": str(CTRL_DIR), "baseline_dir": str(BASE_DIR),
              "stages_available": [s[0] for s in stages], "features": {}}

    stage_arrays = {name: (load_ctx(pc), load_ctx(pb)) for name, pc, pb in stages}

    for feat_id, info in FEATS.items():
        sign = info["sign"]; cy, cx = info["cy"], info["cx"]; frac = info["frac"]
        stations = stations_of(feat_id)
        feat_report = {"stations": {}}
        for st in stations:
            idx = nearest_dense_idx(frac, st["frac"])
            gy, gx = float(cy[idx]), float(cx[idx])
            design_delta_here = None
            # the design's own delta at this point, from control_design.npz's canvas-local delta_z_start
            ly_canvas = gy - canvas_y0; lx_canvas = gx - canvas_x0
            dz_canvas = cd["delta_z_start"]
            design_delta_here = float(ndimage.map_coordinates(dz_canvas, [[ly_canvas], [lx_canvas]], order=1, mode="nearest")[0])
            st_report = {"label": st["label"], "frac": st["frac"], "y": gy, "x": gx,
                         "design_width_km": st["width_km"], "design_delta_m": design_delta_here, "by_stage": {}}
            _, normal_px = tangent_normal_px(cy, cx, idx)
            for name, _pc, _pb in stages:
                ctrl_ctx, base_ctx = stage_arrays[name]
                ctrl_val = ctx_value_at(ctrl_ctx, gy, gx)
                base_val = ctx_value_at(base_ctx, gy, gx)
                delta_cb = ctrl_val - base_val
                retained_pct = (100.0 * delta_cb / design_delta_here) if abs(design_delta_here) > 1e-6 else None
                offs, ctrl_prof = cross_section(ctrl_ctx, gy, gx, normal_px)
                _, base_prof = cross_section(base_ctx, gy, gx, normal_px)
                diff_prof = ctrl_prof - base_prof
                hm = half_max_width(offs, diff_prof, sign)
                within_30pct = (retained_pct is not None) and (sign * delta_cb > 0) and (70.0 <= retained_pct <= 130.0)
                st_report["by_stage"][name] = dict(
                    control_value_m=ctrl_val, baseline_value_m=base_val, delta_control_minus_baseline_m=delta_cb,
                    retained_pct_of_design=retained_pct, right_sign=bool(sign * delta_cb > 0) if delta_cb != 0 else None,
                    within_30pct_target=bool(within_30pct),
                    cross_section_peak_m=hm["peak"], cross_section_offset_km=hm["offset_km"],
                    cross_section_width_km=hm["width_km"], cross_section_peak_found=hm["found"])
            feat_report["stations"][st["label"]] = st_report
        report["features"][feat_id] = feat_report

    # ---- junction bed monotonicity (CONTROL run, fitted stage): tributary head -> junction -> trunk mouth --------
    trunk = FEATS["trunk_valley_1"]; trib = FEATS["tributary_1"]
    trunk_order = np.argsort(-trunk["frac"])
    trunk_y_ds = trunk["cy"][trunk_order]; trunk_x_ds = trunk["cx"][trunk_order]
    path_y = np.concatenate([trib["cy"], trunk_y_ds]); path_x = np.concatenate([trib["cx"], trunk_x_ds])
    mono_report = {}
    for name, _pc, _pb in stages:
        ctrl_ctx, base_ctx = stage_arrays[name]
        prof_c = np.array([ctx_value_at(ctrl_ctx, y, x) for y, x in zip(path_y, path_x)])
        prof_b = np.array([ctx_value_at(base_ctx, y, x) for y, x in zip(path_y, path_x)])
        d_c = np.diff(prof_c); d_b = np.diff(prof_b)
        mono_report[name] = dict(control_uphill_steps=int((d_c > 0.01).sum()), control_n=len(d_c),
                                 control_max_uphill_m=float(d_c.max()) if len(d_c) else 0.0,
                                 baseline_uphill_steps=int((d_b > 0.01).sum()),
                                 baseline_max_uphill_m=float(d_b.max()) if len(d_b) else 0.0)
    report["junction_bed_monotonicity_trib_head_to_trunk_mouth"] = mono_report

    # ---- outside-footprint change check: control vs baseline, OUTSIDE (control footprint + 5 km) ------------------
    # the footprint = valley_weight>0 | divide_weight>0 on the control npz's small canvas; dilate by 5 km in native
    # pixels (row step SY km constant; column step varies with row -- use the canvas-centre row's gxx for a single
    # scalar dilation radius, conservative since gxx shrinks poleward making 5 km MORE columns there, i.e. the
    # dilation footprint in physical km is >= 5 km at the canvas's southern (more negative lat) rows).
    if ("fitted", None, None) or True:
        name = "fitted"
        if name in stage_arrays:
            ctrl_ctx, base_ctx = stage_arrays[name]
            footprint_canvas = (cd["valley_weight"] > 0) | (cd["divide_weight"] > 0)
            gxx_centre = gxx_at_row(canvas_y0 + canvas_h / 2.0)
            dil_y = int(np.ceil(5.0 / SY)); dil_x = int(np.ceil(5.0 / gxx_centre))
            footprint_dil_canvas = ndimage.binary_dilation(footprint_canvas, structure=np.ones((2 * dil_y + 1, 2 * dil_x + 1), bool))
            footprint_ctx = np.zeros((CTX["h"], CTX["w"]), bool)
            # place canvas (sheet-native offsets) into the context frame (CTX_Y0/X0 offsets)
            wy0 = canvas_y0 - CTX_Y0; wx0 = canvas_x0 - CTX_X0
            footprint_ctx[wy0:wy0 + canvas_h, wx0:wx0 + canvas_w] = footprint_dil_canvas
            outside = ~footprint_ctx
            diff = np.abs(ctrl_ctx - base_ctx)
            p99_outside = float(np.percentile(diff[outside], 99))
            max_outside = float(diff[outside].max())
            n_outside_gt1m = int((diff[outside] > 1.0).sum())
            report["outside_footprint_change_fitted_stage"] = dict(
                footprint_plus_5km_px=int(footprint_ctx.sum()), outside_px=int(outside.sum()),
                p99_abs_change_m=round(p99_outside, 4), max_abs_change_m=round(max_outside, 4),
                n_outside_px_changed_gt_1m=n_outside_gt1m,
                note="control (v42, driver run) vs outD_b (v41 baseline, SAME window/args/unedited field) outside "
                     "the control footprint + 5 km; valid as a v42-no-control proxy because the null-path proof "
                     "showed v42 with no --control is byte-identical to v41 on this driver's own code paths, and "
                     "outD_b was produced BY v41 on this exact window/args/field.")

    out_path = HERE / OUT_NAME
    out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("wrote", out_path)
    # ---- quick pass/fail summary printed to stdout -----------------------------------------------------------------
    fitted_ok = []
    for feat_id, fr in report["features"].items():
        for label, st in fr["stations"].items():
            by = st["by_stage"].get("fitted")
            if by:
                fitted_ok.append((feat_id, label, by["retained_pct_of_design"], by["right_sign"], by["within_30pct_target"]))
    print("FITTED-STAGE per-station (feature, station, retained_pct, right_sign, within_30pct):")
    for row in fitted_ok:
        print(" ", row)
    mono_fit = mono_report.get("fitted")
    print("junction monotonicity (fitted):", mono_fit)
    if "outside_footprint_change_fitted_stage" in report:
        print("outside-footprint p99/max (fitted):", report["outside_footprint_change_fitted_stage"]["p99_abs_change_m"],
              report["outside_footprint_change_fitted_stage"]["max_abs_change_m"])


if __name__ == "__main__":
    main()
