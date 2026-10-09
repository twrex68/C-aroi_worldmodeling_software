"""S13 W0.5 proof 1 -- measure the control design's survival at every pipeline stage.
Compares the CONTROL run (edited field) against the BASELINE run (unedited field) on the same context window,
isolating the design's own effect as control-minus-baseline, and relates it back to the intended design (from
control_design.npz) and to the (1-q1) attenuation the brief's formula predicts.

Run from this workspace after outD_a/outD_b (and, where available, glacial_a/b, integrity_a/b) exist.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v3 as G3

HERE = Path(__file__).parent
SLUG = "ela_tarem"
SY = 1.9339523

design = json.loads((HERE / "control_design.json").read_text(encoding="utf-8"))
CTX = design["window"]["context"]
CTX_Y0, CTX_X0 = CTX["y0"], CTX["x0"]

cd = np.load(HERE / "control_design.npz")
canvas_y0 = int(cd["canvas_y0"]); canvas_x0 = int(cd["canvas_x0"])
canvas_h = int(cd["canvas_h"]); canvas_w = int(cd["canvas_w"])
rel_y0 = int(cd["rel_y0"]); rel_x0 = int(cd["rel_x0"])   # canvas offset within the context array

g = G3.sheet_geom(SLUG)
_rows = np.arange(CTX_Y0, CTX_Y0 + CTX["h"])
_gp = g.geom_grid(_rows, np.array([CTX_X0 + CTX["w"] / 2.0]))
GXX_BY_ROW = np.asarray(_gp["gxx"], np.float64)[:, 0]


def gxx_at_row(y_global):
    idx = int(round(y_global)) - CTX_Y0
    idx = min(max(idx, 0), len(GXX_BY_ROW) - 1)
    return float(GXX_BY_ROW[idx])


def crop_canvas_from_context(arr_context):
    """arr_context: array shaped like the CONTEXT window (origin CTX_Y0,CTX_X0). Returns the canvas crop."""
    return np.array(arr_context[rel_y0:rel_y0 + canvas_h, rel_x0:rel_x0 + canvas_w], dtype=np.float64)


# ---- design truth (canvas-shaped) --------------------------------------------------------------------------------
z0_canvas = cd["z_start_original"].astype(np.float64)
z1_canvas_design = cd["z_start_edited"].astype(np.float64)
delta_design_canvas = cd["delta_z_start"].astype(np.float64)   # control - baseline AT the z_start stage, by construction

FEATS = {
    "trunk_valley_1": dict(y0=int(cd["trunk_y0"]), x0=int(cd["trunk_x0"]), cy=cd["trunk_centre_y"], cx=cd["trunk_centre_x"],
                            frac=cd["trunk_centre_frac"], sign=-1, length_km=float(cd["trunk_length_km"])),
    "tributary_1": dict(y0=int(cd["trib_y0"]), x0=int(cd["trib_x0"]), cy=cd["trib_centre_y"], cx=cd["trib_centre_x"],
                         frac=cd["trib_centre_frac"], sign=-1, length_km=float(cd["trib_length_km"])),
    "divide_1": dict(y0=int(cd["divide_y0"]), x0=int(cd["divide_x0"]), cy=cd["divide_centre_y"], cx=cd["divide_centre_x"],
                      frac=cd["divide_centre_frac"], sign=+1, length_km=float(cd["divide_length_km"])),
}


def canvas_value_at(arr_canvas, gy, gx, order=1):
    """Bilinear-sample arr_canvas (shape canvas_h x canvas_w, origin canvas_y0,canvas_x0) at GLOBAL native (gy,gx)."""
    ly = gy - canvas_y0; lx = gx - canvas_x0
    return float(ndimage.map_coordinates(arr_canvas, [[ly], [lx]], order=order, mode="nearest")[0])


def tangent_normal_px(dense_y, dense_x, i, span=3):
    """Unit TANGENT and NORMAL directions at dense centreline sample i, expressed as PIXEL steps for a 1-km physical
    step (diagonal anisotropic metric; gxy=gyx=0 in this window)."""
    i0 = max(i - span, 0); i1 = min(i + span, len(dense_y) - 1)
    dy = dense_y[i1] - dense_y[i0]; dx = dense_x[i1] - dense_x[i0]
    gxx = gxx_at_row(dense_y[i])
    ty_km = dy * SY; tx_km = dx * gxx
    norm = np.hypot(ty_km, tx_km)
    if norm < 1e-9:
        return (1.0 / SY, 0.0), (0.0, 1.0 / gxx)
    ty_km, tx_km = ty_km / norm, tx_km / norm       # unit tangent in km-space
    ny_km, nx_km = -tx_km, ty_km                     # unit normal in km-space (rotate 90)
    # a 1 km physical step along the normal direction, expressed in pixel (dy,dx)
    normal_px = (ny_km / SY, nx_km / gxx)
    tangent_px = (ty_km / SY, tx_km / gxx)
    return tangent_px, normal_px


def cross_section(arr_canvas, gy, gx, normal_px, half_len_km=14.0, step_km=0.25):
    offsets = np.arange(-half_len_km, half_len_km + 1e-9, step_km)
    ys = gy - canvas_y0 + offsets * normal_px[0]
    xs = gx - canvas_x0 + offsets * normal_px[1]
    vals = ndimage.map_coordinates(arr_canvas, [ys, xs], order=1, mode="nearest")
    return offsets, vals


def half_max_width(offsets, profile, sign):
    """profile is CONTROL-BASELINE along the cross-section; sign=-1 (valley, look for a minimum) or +1 (divide, max)."""
    sgn_profile = profile * sign   # now we always look for a MAXIMUM (a positive bump)
    i_pk = int(np.argmax(sgn_profile))
    pk = sgn_profile[i_pk]
    if pk <= 0:
        return dict(peak=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=0.0, found=False)
    half = pk / 2.0
    # walk left/right from the peak to the half-max crossing
    li = i_pk
    while li > 0 and sgn_profile[li] > half:
        li -= 1
    ri = i_pk
    while ri < len(sgn_profile) - 1 and sgn_profile[ri] > half:
        ri += 1
    width_km = offsets[ri] - offsets[li]
    return dict(peak=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=float(width_km), found=True)


def stations_of(feat_id):
    for f in design["features"]:
        if f["id"] == feat_id:
            return f["stations"]
    raise KeyError(feat_id)


def nearest_dense_idx(frac_arr, target_frac):
    return int(np.argmin(np.abs(frac_arr - target_frac)))


# ---- stage registry: fill in paths that exist; skip stages whose outputs are not yet available ------------------
def stage_paths():
    stages = []
    stages.append(("z_start_edit", None, None))  # handled specially (already canvas-cropped in control_design.npz)
    a_out = HERE / "outD_a"; b_out = HERE / "outD_b"
    for name, fname in (("pre_raise_start", f"{SLUG}_lem_start.npy"),
                         ("raw", f"{SLUG}_lem_raw.npy"),
                         ("fitted", f"{SLUG}_lem.npy")):
        pa, pb = a_out / fname, b_out / fname
        if pa.exists() and pb.exists():
            stages.append((name, pa, pb))
    ga, gb = HERE / "glacial_a" / f"{SLUG}_glacial.npy", HERE / "glacial_b" / f"{SLUG}_glacial.npy"
    if ga.exists() and gb.exists():
        stages.append(("glacial", ga, gb))
    ia = HERE / "integrity_a" / f"{SLUG}_elev_integrity.npy"
    ib = HERE / "integrity_b" / f"{SLUG}_elev_integrity.npy"
    if ia.exists() and ib.exists():
        stages.append(("integrity", ia, ib))
    sa = HERE / "seam_a" / f"{SLUG}_lem.npy"
    sb = HERE / "seam_b" / f"{SLUG}_lem.npy"
    if sa.exists() and sb.exists():
        stages.append(("seam", sa, sb))
    return stages


def load_canvas_pair(name, pa, pb):
    if name == "z_start_edit":
        return z1_canvas_design, z0_canvas  # control, baseline (already canvas-shaped)
    ca = np.load(pa, mmap_mode="r")
    cb = np.load(pb, mmap_mode="r")
    return crop_canvas_from_context(ca), crop_canvas_from_context(cb)


def main():
    stages = stage_paths()
    print("stages available:", [s[0] for s in stages])
    report = {"schema": "cearoi_s13_survival_table_v1", "stages_available": [s[0] for s in stages], "features": {}}

    # ---- static field params along the design line (k_mult, u_shape, acc_crit_km2) --------------------------------
    RF = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\intermediates\rf1")
    F = np.load(RF / "uplift_field_20261003_m1_ela_tarem" / f"{SLUG}_uplift_field.npz")
    k_mult = F["k_mult"]; u_shape = F["u_shape"]; acc_crit = F["acc_crit_km2"]
    field_along = {}
    for feat_id, info in FEATS.items():
        cy, cx = info["cy"], info["cx"]
        iy = np.clip(np.round(cy).astype(int), 0, k_mult.shape[0] - 1)
        ix = np.clip(np.round(cx).astype(int), 0, k_mult.shape[1] - 1)
        km_ = k_mult[iy, ix]; us_ = u_shape[iy, ix]; ac_ = acc_crit[iy, ix]
        field_along[feat_id] = dict(
            k_mult_p10_p50_p90=[float(np.percentile(km_, q)) for q in (10, 50, 90)],
            u_shape_p10_p50_p90=[float(np.percentile(us_, q)) for q in (10, 50, 90)],
            acc_crit_km2_p10_p50_p90=[float(np.percentile(ac_, q)) for q in (10, 50, 90)],
        )
    report["field_params_along_design_line"] = field_along

    for feat_id, info in FEATS.items():
        sign = info["sign"]
        cy, cx = info["cy"], info["cx"]; frac = info["frac"]
        stations = stations_of(feat_id)
        feat_report = {"length_km": info["length_km"], "stations": {}}
        for st in stations:
            idx = nearest_dense_idx(frac, st["frac"])
            gy, gx = float(cy[idx]), float(cx[idx])
            design_delta_here = canvas_value_at(delta_design_canvas, gy, gx)
            st_report = {"label": st["label"], "frac": st["frac"], "y": gy, "x": gx,
                         "design_width_km": st["width_km"], "design_delta_m": design_delta_here,
                         "by_stage": {}}
            _, normal_px = tangent_normal_px(cy, cx, idx)
            for name, pa, pb in stages:
                ctrl_canvas, base_canvas = load_canvas_pair(name, pa, pb)
                ctrl_val = canvas_value_at(ctrl_canvas, gy, gx)
                base_val = canvas_value_at(base_canvas, gy, gx)
                delta_cb = ctrl_val - base_val
                retained_pct = (100.0 * delta_cb / design_delta_here) if abs(design_delta_here) > 1e-6 else None
                offs, ctrl_prof = cross_section(ctrl_canvas, gy, gx, normal_px)
                _, base_prof = cross_section(base_canvas, gy, gx, normal_px)
                diff_prof = ctrl_prof - base_prof
                hm = half_max_width(offs, diff_prof, sign)
                st_report["by_stage"][name] = dict(
                    control_value_m=ctrl_val, baseline_value_m=base_val, delta_control_minus_baseline_m=delta_cb,
                    retained_pct_of_design=retained_pct,
                    cross_section_peak_m=hm["peak"], cross_section_offset_km=hm["offset_km"],
                    cross_section_width_km=hm["width_km"], cross_section_peak_found=hm["found"])
            feat_report["stations"][st["label"]] = st_report
        report["features"][feat_id] = feat_report

    # ---- junction bed monotonicity (control): tributary head -> junction -> trunk mouth, per stage ----------------
    trunk = FEATS["trunk_valley_1"]; trib = FEATS["tributary_1"]
    # concatenate tributary (head->junction) then trunk (junction->end), in downstream order mouth<-...<-end? the
    # trunk's own dense order is mouth(frac0)->end(frac1); downstream = decreasing frac (toward the mouth). We check
    # the combined path from trib head -> junction -> trunk mouth (the natural flow direction) for the CONTROL run.
    trunk_order = np.argsort(-trunk["frac"])  # frac 1 (end) -> 0 (mouth): downstream order
    trunk_y_ds = trunk["cy"][trunk_order]; trunk_x_ds = trunk["cx"][trunk_order]
    # trib head -> junction is frac 0 -> 1 already in dense order
    path_y = np.concatenate([trib["cy"], trunk_y_ds])
    path_x = np.concatenate([trib["cx"], trunk_x_ds])
    mono_report = {}
    for name, pa, pb in stages:
        ctrl_canvas, base_canvas = load_canvas_pair(name, pa, pb)
        prof_c = np.array([canvas_value_at(ctrl_canvas, y, x) for y, x in zip(path_y, path_x)])
        prof_b = np.array([canvas_value_at(base_canvas, y, x) for y, x in zip(path_y, path_x)])
        d_c = np.diff(prof_c); d_b = np.diff(prof_b)
        mono_report[name] = dict(
            control_uphill_steps=int((d_c > 0.01).sum()), control_n=len(d_c),
            control_max_uphill_m=float(d_c.max()) if len(d_c) else 0.0,
            baseline_uphill_steps=int((d_b > 0.01).sum()),
            baseline_max_uphill_m=float(d_b.max()) if len(d_b) else 0.0,
        )
    report["junction_bed_monotonicity_trib_head_to_trunk_mouth"] = mono_report

    out_path = HERE / "survival_table.json"
    out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
