"""S13 glacial v7 (plan r2 Sec4.1c) -- independent acceptance measurement.

Adapted from builder_G6/measure_g6.py (same methodology: recompute station coordinates independently from
control_design.npz/json rather than trusting the producer's own control_carve_report.json; compare CONTROL vs
BASELINE at the glacial and integrity stages, at the 8 design stations, plus junction-bed monotonicity and an
outside-corridor bit-identity check). v7 adds a SECOND reporting column per station: the "cap-feasible" delta --
an INDEPENDENT recomputation (not trusting the producer's report) of what the --control-rcap cap + the
--mono-max-extra-m bounded monotonicity correction actually permits at that exact dense point -- so a station
where the cap binds is judged against what was achievable, not only against the raw -300/-300/+150 m design ask.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage

sys.path.insert(0, r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")
import cearoi_s12_sheet_geom_v1 as SGEO1
import cearoi_s12_sheet_geom_v3 as G3

HERE = Path(__file__).parent
P1 = HERE.parent / "builder_P1"
SLUG = "ela_tarem"
SY = 1.9339523  # km/row, constant in this window (control_design.json geometry_note)
CONTROL_RCAP = 0.7          # must match cmd_ctrl_v7.json's --control-set
MONO_MAX_EXTRA_M = 50.0     # must match cmd_ctrl_v7.json's --control-set (its default, not overridden)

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
                                              else float(feat["crest_band_m_above_local_upland"])),
                              floor_depth_m=feat.get("floor_depth_m_below_local_upland"))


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


# ---- INDEPENDENT recomputation of the cap-feasible delta at every dense point of trunk_valley_1/tributary_1 -------
# (does not read l3_glacial_v7's own control_carve_report.json for this; only control_design.npz/json + Stage D zD)
zD_full = np.load(P1 / "outD_b" / f"{SLUG}_lem.npy").astype(np.float64)
Hf, Wf = zD_full.shape
nt1 = SGEO1.sheet_geom(SLUG, Hf, Wf)
dy1, dx1 = nt1.mean_step_km(); step1 = 0.5 * (dy1 + dx1)
n10 = max(3, int(round(10.0 / step1)) | 1)
relief10_full = ndimage.maximum_filter(zD_full, size=n10) - zD_full
sigma_px = 30.0 / step1
local_upland_full = ndimage.gaussian_filter(zD_full, sigma=sigma_px, mode="nearest")
cap_field_full = CONTROL_RCAP * relief10_full

CAP_FEASIBLE = {}   # fid -> dict(floor_final=array, cap_here=array, deep_raw=array)
DOWNSTREAM_REVERSED = {"trunk_valley": True, "tributary_valley": False}
for fid, f in FEATS.items():
    if f["kind"] not in DOWNSTREAM_REVERSED:
        continue
    cy, cx, cf = f["cy"] - CTX_Y0, f["cx"] - CTX_X0, f["cf"]
    n = len(cf)
    iy_ = np.clip(np.round(cy).astype(np.int64), 0, Hf - 1)
    ix_ = np.clip(np.round(cx).astype(np.int64), 0, Wf - 1)
    upl_here = local_upland_full[iy_, ix_]
    zD_here = zD_full[iy_, ix_]
    fdepth = f["floor_depth_m"]
    ftarget_raw = upl_here - fdepth
    deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)
    cap_here = cap_field_full[iy_, ix_]
    deep_capped = np.minimum(deep_raw, cap_here)
    floor_capped = zD_here - deep_capped
    idx_all = np.arange(n)
    ds_order = idx_all[::-1] if DOWNSTREAM_REVERSED[f["kind"]] else idx_all
    floor_mono = floor_capped.copy()
    run_min = np.inf
    for k in ds_order:
        if floor_capped[k] < run_min:
            run_min = floor_capped[k]
        floor_mono[k] = run_min
    deep_mono = zD_here - floor_mono
    cap_allow = cap_here + MONO_MAX_EXTRA_M
    deep_final = np.minimum(deep_mono, cap_allow)
    floor_final = zD_here - deep_final
    CAP_FEASIBLE[fid] = dict(zD_here=zD_here, cap_here=cap_here, deep_raw=deep_raw, deep_capped=deep_capped,
                              floor_final=floor_final, deep_final=deep_final,
                              cap_bound=(deep_raw > cap_here + 1e-6))


def load_pair(name_pattern):
    base = np.load(HERE / name_pattern.format("null_v7_off"), mmap_mode="r").astype(np.float64)
    ctrl = np.load(HERE / name_pattern.format("ctrl_v7"), mmap_mode="r").astype(np.float64)
    return base, ctrl


STAGE_DIRS = {
    "glacial": dict(baseline="null_v7_off/ela_tarem_glacial.npy", control="ctrl_v7/ela_tarem_glacial.npy"),
    "integrity": dict(baseline="integrity_baseline/ela_tarem_elev_integrity.npy", control="integrity_control/ela_tarem_elev_integrity.npy"),
}

arrays = {}
for stage, d in STAGE_DIRS.items():
    arrays[stage] = dict(
        baseline=np.load(HERE / d["baseline"], mmap_mode="r").astype(np.float64),
        control=np.load(HERE / d["control"], mmap_mode="r").astype(np.float64),
    )

report = {"schema": "cearoi_s13_glacial_v7_acceptance_v1", "window_context": CTX,
          "control_rcap": CONTROL_RCAP, "mono_max_extra_m": MONO_MAX_EXTRA_M, "features": {}}

for fid, f in FEATS.items():
    sign = f["sign"]; design_delta = f["design_delta_m"]
    feat_report = {"kind": f["kind"], "design_delta_m": design_delta, "stations": {}}
    for st in f["stations"]:
        ly, lx, j = station_local_yx(fid, st["frac"])
        st_rep = {"label": st["label"], "frac": st["frac"], "y_local": ly, "x_local": lx, "design_width_km": st.get("width_km")}
        normal = tangent_normal_px(f["cy"], f["cx"], j)
        cap_feas = CAP_FEASIBLE.get(fid)
        cap_feasible_delta = None
        cap_bound_here = None
        if cap_feas is not None:
            cap_feasible_delta = float(sign) * float(cap_feas["deep_final"][j])
            cap_bound_here = bool(cap_feas["cap_bound"][j])
        by_stage = {}
        for stage, arrd in arrays.items():
            base_val = sample(arrd["baseline"], ly, lx)
            ctrl_val = sample(arrd["control"], ly, lx)
            delta_cb = ctrl_val - base_val
            retained_pct_raw = 100.0 * delta_cb / design_delta if abs(design_delta) > 1e-6 else None
            retained_pct_capfeas = (100.0 * delta_cb / cap_feasible_delta
                                     if (cap_feasible_delta is not None and abs(cap_feasible_delta) > 1e-6) else None)
            right_sign = (delta_cb * sign) >= -1e-6
            offs, base_prof = cross_section(arrd["baseline"], ly, lx, normal)
            _, ctrl_prof = cross_section(arrd["control"], ly, lx, normal)
            diff_prof = ctrl_prof - base_prof
            hm = half_max_width_and_offset(offs, diff_prof, sign)
            by_stage[stage] = dict(baseline_m=base_val, control_m=ctrl_val, delta_control_minus_baseline_m=delta_cb,
                                    retained_pct_of_raw_design=retained_pct_raw,
                                    retained_pct_of_cap_feasible=retained_pct_capfeas,
                                    right_sign=bool(right_sign),
                                    within_30pct_of_raw_design=(abs(retained_pct_raw - 100.0) <= 30.0) if retained_pct_raw is not None else None,
                                    within_30pct_of_cap_feasible=(abs(retained_pct_capfeas - 100.0) <= 30.0) if retained_pct_capfeas is not None else None,
                                    cross_section_peak_m=hm["peak_m"], cross_section_offset_km=hm["offset_km"],
                                    cross_section_width_km=hm["width_km"], cross_section_found=hm["found"])
        st_rep["cap_bound_here"] = cap_bound_here
        st_rep["cap_feasible_delta_m"] = cap_feasible_delta
        st_rep["by_stage"] = by_stage
        feat_report["stations"][st["label"]] = st_rep
    report["features"][fid] = feat_report

# ---- junction bed monotonicity (CONTROL run): tributary head -> junction -> trunk mouth -------------------------
trunk = FEATS["trunk_valley_1"]; trib = FEATS["tributary_1"]
trunk_order = np.argsort(-trunk["cf"])
trunk_y_ds_g, trunk_x_ds_g = trunk["cy"][trunk_order], trunk["cx"][trunk_order]
path_y_g = np.concatenate([trib["cy"], trunk_y_ds_g])
path_x_g = np.concatenate([trib["cx"], trunk_x_ds_g])
path_y_l = path_y_g - CTX_Y0; path_x_l = path_x_g - CTX_X0
mono = {}
for stage, arrd in arrays.items():
    prof_c = np.array([sample(arrd["control"], y, x) for y, x in zip(path_y_l, path_x_l)])
    prof_b = np.array([sample(arrd["baseline"], y, x) for y, x in zip(path_y_l, path_x_l)])
    d_c = np.diff(prof_c); d_b = np.diff(prof_b)
    mono[stage] = dict(control_uphill_steps_gt01m=int((d_c > 0.01).sum()), n=len(d_c),
                        control_max_uphill_m=float(d_c.max()) if len(d_c) else 0.0,
                        control_uphill_steps_gt20m=int((d_c > 20.0).sum()),
                        baseline_uphill_steps_gt01m=int((d_b > 0.01).sum()),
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

# ---- v5/v7 gates (as reported by the producers themselves) -------------------------------------------------------
rep_base = json.loads((HERE / "null_v7_off" / "report.json").read_text(encoding="utf-8"))
rep_ctrl = json.loads((HERE / "ctrl_v7" / "report.json").read_text(encoding="utf-8"))
report["glacial_gates"] = dict(baseline=rep_base["gates"], baseline_all_green=rep_base["all_green"],
                                control=rep_ctrl["gates"], control_all_green=rep_ctrl["all_green"])
report["control_carve_report_producer"] = json.loads((HERE / "ctrl_v7" / "control_carve_report.json").read_text(encoding="utf-8"))

integ_base = json.loads((HERE / "integrity_baseline" / "integrity.json").read_text(encoding="utf-8"))
integ_ctrl = json.loads((HERE / "integrity_control" / "integrity.json").read_text(encoding="utf-8"))
report["integrity_summary"] = dict(
    baseline=dict(residual_depressions=integ_base["after"]["residual_depressions"], unresolved_km2=integ_base["after"]["unresolved_km2"]),
    control=dict(residual_depressions=integ_ctrl["after"]["residual_depressions"], unresolved_km2=integ_ctrl["after"]["unresolved_km2"]),
    aggregates_unchanged=bool(integ_base["after"]["residual_depressions"] == integ_ctrl["after"]["residual_depressions"]
                               and integ_base["after"]["unresolved_km2"] == integ_ctrl["after"]["unresolved_km2"]),
)

# ---- Gap #1 specific verification: "trunk inland end" must now keep the native carve (right sign) -----------------
g1_station = report["features"]["trunk_valley_1"]["stations"]["inland end"]
report["gap1_verification"] = dict(
    station="trunk_valley_1:inland end",
    glacial_right_sign=g1_station["by_stage"]["glacial"]["right_sign"],
    glacial_delta_m=g1_station["by_stage"]["glacial"]["delta_control_minus_baseline_m"],
    integrity_right_sign=g1_station["by_stage"]["integrity"]["right_sign"],
    integrity_delta_m=g1_station["by_stage"]["integrity"]["delta_control_minus_baseline_m"],
)

out_path = HERE / "acceptance_table.json"
out_path.write_text(json.dumps(report, indent=1), encoding="utf-8")
print("wrote", out_path)

# ---- console summary -----------------------------------------------------------------------------------------
for fid, fr in report["features"].items():
    print(f"\n=== {fid} ({fr['kind']}, design_delta={fr['design_delta_m']} m) ===")
    for label, st in fr["stations"].items():
        g_ = st["by_stage"]["glacial"]; i_ = st["by_stage"]["integrity"]
        rp = g_['retained_pct_of_raw_design']; cp = g_['retained_pct_of_cap_feasible']
        cfd = st['cap_feasible_delta_m']
        print(f"  {label:45s} cap_bound={str(st['cap_bound_here']):5s} cap_feas_delta={str(cfd):>10s} "
              f"glacial: delta={g_['delta_control_minus_baseline_m']:8.1f}m raw%={str(rp):>8s} capfeas%={str(cp):>8s} sign_ok={g_['right_sign']} | "
              f"integrity: delta={i_['delta_control_minus_baseline_m']:8.1f}m sign_ok={i_['right_sign']}")
print("\ngap1_verification:", json.dumps(report["gap1_verification"], indent=1))
print("\njunction monotonicity:", json.dumps(mono, indent=1))
print("\noutside-corridor:", json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "examples"} for k, v in outside.items()}, indent=1))
print("\nglacial gates baseline all_green:", rep_base["all_green"], " control all_green:", rep_ctrl["all_green"])
print("\nintegrity_summary:", json.dumps(report["integrity_summary"], indent=1))
