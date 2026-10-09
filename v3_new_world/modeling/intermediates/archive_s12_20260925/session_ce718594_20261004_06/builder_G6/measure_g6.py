"""S13 glacial v6 (plan r2 Sec4.1b) -- independent acceptance measurement.

Compares the CONTROL run (l3_glacial_v6.py --control) against the BASELINE run (same window, no --control; proven
bit-exact to the installed l3_glacial_v5.py) at the glacial and integrity stages, at the 8 design stations (3 trunk +
3 tributary + 2 divide -- divide is NOT carved by this mechanism, measured anyway for the honest record), plus
junction-bed monotonicity and an outside-corridor bit-identity check. Recomputes station coordinates independently
from control_design.npz/json rather than trusting v6's own control_carve_report.json (cross-checked against it, not
substituted by it).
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
SY = 1.9339523  # km/row, constant in this window (control_design.json geometry_note)

design = json.loads((P1 / "control_design.json").read_text(encoding="utf-8"))
CTX = design["window"]["context"]
CTX_Y0, CTX_X0, CTX_H, CTX_W = CTX["y0"], CTX["x0"], CTX["h"], CTX["w"]

cd = np.load(P1 / "control_design.npz")

g = G3.sheet_geom(SLUG)
_rows = np.arange(CTX_Y0, CTX_Y0 + CTX_H)
_gp = g.geom_grid(_rows, np.array([CTX_X0 + CTX_W / 2.0]))
GXX_BY_ROW = np.asarray(_gp["gxx"], np.float64)[:, 0]


def gxx_at_row(y_global):
    idx = int(round(y_global)) - CTX_Y0
    idx = min(max(idx, 0), len(GXX_BY_ROW) - 1)
    return float(GXX_BY_ROW[idx])


FEATS = {}
for feat in design["features"]:
    kind = feat["kind"]
    prefix = {"trunk_valley": "trunk", "tributary_valley": "trib", "divide_segment": "divide"}[kind]
    cy = np.asarray(cd[f"{prefix}_centre_y"], np.float64)
    cx = np.asarray(cd[f"{prefix}_centre_x"], np.float64)
    cf = np.asarray(cd[f"{prefix}_centre_frac"], np.float64)
    FEATS[feat["id"]] = dict(prefix=prefix, cy=cy, cx=cx, cf=cf, stations=feat["stations"], kind=kind,
                              sign=(-1 if kind != "divide_segment" else +1),
                              design_delta_m=(-float(feat["floor_depth_m_below_local_upland"]) if kind != "divide_segment"
                                              else float(feat["crest_band_m_above_local_upland"])))


def to_local(y_global, x_global):
    return y_global - CTX_Y0, x_global - CTX_X0


def sample(arr, y_local, x_local, order=1):
    return float(ndimage.map_coordinates(arr, [[y_local], [x_local]], order=order, mode="nearest")[0])


def tangent_normal_px(dense_y, dense_x, i, span=3):
    i0 = max(i - span, 0); i1 = min(i + span, len(dense_y) - 1)
    dy = dense_y[i1] - dense_y[i0]; dx = dense_x[i1] - dense_x[i0]
    gxx = gxx_at_row(dense_y[i])
    ty_km = dy * SY; tx_km = dx * gxx
    norm = np.hypot(ty_km, tx_km)
    if norm < 1e-9:
        return (0.0, 1.0 / gxx)
    ty_km, tx_km = ty_km / norm, tx_km / norm
    ny_km, nx_km = -tx_km, ty_km
    return (ny_km / SY, nx_km / gxx)


def cross_section(arr_local, gy_local, gx_local, normal_px, half_len_km=12.0, step_km=0.2):
    offsets = np.arange(-half_len_km, half_len_km + 1e-9, step_km)
    ys = gy_local + offsets * normal_px[0]
    xs = gx_local + offsets * normal_px[1]
    vals = ndimage.map_coordinates(arr_local, [ys, xs], order=1, mode="nearest")
    return offsets, vals


def half_max_width_and_offset(offsets, diff_prof, sign):
    sgn = diff_prof * sign
    i_pk = int(np.argmax(sgn))
    pk = sgn[i_pk]
    if pk <= 0:
        return dict(peak_m=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=0.0, found=False)
    half = pk / 2.0
    li = i_pk
    while li > 0 and sgn[li] > half:
        li -= 1
    ri = i_pk
    while ri < len(sgn) - 1 and sgn[ri] > half:
        ri += 1
    return dict(peak_m=float(pk * sign), offset_km=float(offsets[i_pk]), width_km=float(offsets[ri] - offsets[li]), found=True)


def station_local_yx(fid, frac):
    f = FEATS[fid]
    j = int(np.argmin(np.abs(f["cf"] - frac)))
    gy, gx = f["cy"][j], f["cx"][j]
    ly, lx = to_local(gy, gx)
    return ly, lx, j


def load_pair(name_pattern):
    base = np.load(HERE / name_pattern.format("null_v5"), mmap_mode="r").astype(np.float64)
    ctrl = np.load(HERE / name_pattern.format("ctrl_v6"), mmap_mode="r").astype(np.float64)
    return base, ctrl


STAGES = {
    "glacial": "{0}/ela_tarem_glacial.npy",
    "integrity": "{0}/ela_tarem_elev_integrity.npy",
}
# integrity dirs are named differently from the glacial dirs; map explicitly
STAGE_DIRS = {
    "glacial": dict(baseline="null_v5/ela_tarem_glacial.npy", control="ctrl_v6/ela_tarem_glacial.npy"),
    "integrity": dict(baseline="integrity_baseline/ela_tarem_elev_integrity.npy", control="integrity_control/ela_tarem_elev_integrity.npy"),
}

arrays = {}
for stage, d in STAGE_DIRS.items():
    arrays[stage] = dict(
        baseline=np.load(HERE / d["baseline"], mmap_mode="r").astype(np.float64),
        control=np.load(HERE / d["control"], mmap_mode="r").astype(np.float64),
    )

report = {"schema": "cearoi_s13_glacial_v6_acceptance_v1", "window_context": CTX, "features": {}}

TARGET_PCT_LO, TARGET_PCT_HI = -1e9, 1e9  # not used directly; retained_pct is reported, PASS/FAIL judged against +-30% below

for fid, f in FEATS.items():
    sign = f["sign"]; design_delta = f["design_delta_m"]
    feat_report = {"kind": f["kind"], "design_delta_m": design_delta, "stations": {}}
    for st in f["stations"]:
        ly, lx, j = station_local_yx(fid, st["frac"])
        st_rep = {"label": st["label"], "frac": st["frac"], "y_local": ly, "x_local": lx, "design_width_km": st.get("width_km")}
        normal = tangent_normal_px(f["cy"], f["cx"], j)
        by_stage = {}
        for stage, arrd in arrays.items():
            base_val = sample(arrd["baseline"], ly, lx)
            ctrl_val = sample(arrd["control"], ly, lx)
            delta_cb = ctrl_val - base_val
            retained_pct = 100.0 * delta_cb / design_delta if abs(design_delta) > 1e-6 else None
            right_sign = (delta_cb * sign) >= -1e-6  # lowering (sign=-1) wants delta<=0; raising (sign=+1) wants delta>=0
            offs, base_prof = cross_section(arrd["baseline"], ly, lx, normal)
            _, ctrl_prof = cross_section(arrd["control"], ly, lx, normal)
            diff_prof = ctrl_prof - base_prof
            hm = half_max_width_and_offset(offs, diff_prof, sign)
            by_stage[stage] = dict(baseline_m=base_val, control_m=ctrl_val, delta_control_minus_baseline_m=delta_cb,
                                    retained_pct_of_design=retained_pct, right_sign=bool(right_sign),
                                    within_30pct_of_design=(abs(retained_pct - 100.0) <= 30.0) if retained_pct is not None else None,
                                    cross_section_peak_m=hm["peak_m"], cross_section_offset_km=hm["offset_km"],
                                    cross_section_width_km=hm["width_km"], cross_section_found=hm["found"])
        st_rep["by_stage"] = by_stage
        feat_report["stations"][st["label"]] = st_rep
    report["features"][fid] = feat_report

# ---- junction bed monotonicity (CONTROL run): tributary head -> junction -> trunk mouth -------------------------
trunk = FEATS["trunk_valley_1"]; trib = FEATS["tributary_1"]
trunk_order = np.argsort(-trunk["cf"])  # frac 1 (end) -> 0 (mouth): downstream order
trunk_y_ds_g, trunk_x_ds_g = trunk["cy"][trunk_order], trunk["cx"][trunk_order]
path_y_g = np.concatenate([trib["cy"], trunk_y_ds_g])
path_x_g = np.concatenate([trib["cx"], trunk_x_ds_g])
path_y_l = path_y_g - CTX_Y0; path_x_l = path_x_g - CTX_X0
mono = {}
for stage, arrd in arrays.items():
    prof_c = np.array([sample(arrd["control"], y, x) for y, x in zip(path_y_l, path_x_l)])
    prof_b = np.array([sample(arrd["baseline"], y, x) for y, x in zip(path_y_l, path_x_l)])
    d_c = np.diff(prof_c); d_b = np.diff(prof_b)
    mono[stage] = dict(control_uphill_steps=int((d_c > 0.01).sum()), n=len(d_c),
                        control_max_uphill_m=float(d_c.max()) if len(d_c) else 0.0,
                        baseline_uphill_steps=int((d_b > 0.01).sum()),
                        baseline_max_uphill_m=float(d_b.max()) if len(d_b) else 0.0,
                        control_monotone_le20m=bool(d_c.max() <= 20.0) if len(d_c) else True)
report["junction_bed_monotonicity_trib_head_to_trunk_mouth"] = mono

# ---- outside-corridor check: every changed cell (control != baseline) must be within (nearest design half-width + 2 km)
VALLEY_FEATS = [("trunk_valley_1", "trunk"), ("tributary_1", "tributary")]
outside = {}
for stage, arrd in arrays.items():
    diff_mask = np.abs(arrd["control"] - arrd["baseline"]) > 1e-6
    ys, xs = np.nonzero(diff_mask)
    n_changed = len(ys)
    n_outside = 0
    max_excess_km = 0.0
    examples = []
    if n_changed:
        # dense centreline points for the two carved features, in LOCAL coords, with per-point width (km)
        pts = []
        for fid, _ in VALLEY_FEATS:
            f = FEATS[fid]
            ly = f["cy"] - CTX_Y0; lx = f["cx"] - CTX_X0
            st_frac = np.array([s_["frac"] for s_ in f["stations"]])
            st_w = np.array([s_["width_km"] for s_ in f["stations"]])
            order = np.argsort(st_frac)
            w = np.interp(f["cf"], st_frac[order], st_w[order])
            pts.append((ly, lx, w))
        all_ly = np.concatenate([p[0] for p in pts]); all_lx = np.concatenate([p[1] for p in pts]); all_w = np.concatenate([p[2] for p in pts])
        for y_, x_ in zip(ys, xs):
            gxx = gxx_at_row(y_ + CTX_Y0)
            dy_km = (all_ly - y_) * SY; dx_km = (all_lx - x_) * gxx
            dist = np.hypot(dy_km, dx_km)
            k = int(np.argmin(dist))
            allowed = all_w[k] / 2.0 + 2.0
            if dist[k] > allowed:
                n_outside += 1
                excess = float(dist[k] - allowed)
                max_excess_km = max(max_excess_km, excess)
                if len(examples) < 10:
                    examples.append(dict(y_local=int(y_), x_local=int(x_), dist_km=round(float(dist[k]), 3),
                                          allowed_km=round(float(allowed), 3), excess_km=round(excess, 3)))
    outside[stage] = dict(changed_px=int(n_changed), outside_corridor_px=n_outside, max_excess_km=round(max_excess_km, 4),
                           examples=examples)
report["outside_corridor_check"] = outside

# ---- v5/v6 gates (as reported by the producers themselves) -------------------------------------------------------
rep_base = json.loads((HERE / "null_v5" / "report.json").read_text(encoding="utf-8"))
rep_ctrl = json.loads((HERE / "ctrl_v6" / "report.json").read_text(encoding="utf-8"))
report["glacial_gates"] = dict(baseline=rep_base["gates"], baseline_all_green=rep_base["all_green"],
                                control=rep_ctrl["gates"], control_all_green=rep_ctrl["all_green"])
report["control_carve_report"] = json.loads((HERE / "ctrl_v6" / "control_carve_report.json").read_text(encoding="utf-8"))

integ_base = json.loads((HERE / "integrity_baseline" / "integrity.json").read_text(encoding="utf-8"))
integ_ctrl = json.loads((HERE / "integrity_control" / "integrity.json").read_text(encoding="utf-8"))
report["integrity_summary"] = dict(
    baseline=dict(residual_depressions=integ_base["after"]["residual_depressions"], unresolved_km2=integ_base["after"]["unresolved_km2"]),
    control=dict(residual_depressions=integ_ctrl["after"]["residual_depressions"], unresolved_km2=integ_ctrl["after"]["unresolved_km2"]),
)

out_path = HERE / "acceptance_table.json"
out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("wrote", out_path)

# ---- console summary -----------------------------------------------------------------------------------------
for fid, fr in report["features"].items():
    print(f"\n=== {fid} ({fr['kind']}, design_delta={fr['design_delta_m']} m) ===")
    for label, st in fr["stations"].items():
        g_ = st["by_stage"]["glacial"]; i_ = st["by_stage"]["integrity"]
        print(f"  {label:45s} glacial: delta={g_['delta_control_minus_baseline_m']:8.1f}m "
              f"({g_['retained_pct_of_design']!s:>7s}% ) sign_ok={g_['right_sign']} w30={g_['within_30pct_of_design']} "
              f"width={g_['cross_section_width_km']:.2f}km off={g_['cross_section_offset_km']:.2f}km | "
              f"integrity: delta={i_['delta_control_minus_baseline_m']:8.1f}m retained={i_['retained_pct_of_design']!s:>7s}%")
print("\njunction monotonicity:", json.dumps(mono, indent=1))
print("\noutside-corridor:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "examples"} for k, v in outside.items()}, indent=1))
print("\nglacial gates baseline all_green:", rep_base["all_green"], " control all_green:", rep_ctrl["all_green"])
