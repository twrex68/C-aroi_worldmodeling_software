"""Patcher: l3_glacial_v5.py -> l3_glacial_v7.py (plan r2 Sec4.1c -- the ONE fix round on v6's three gaps).

Targeted string replacements on a COPY of the installed l3_glacial_v5.py; each replacement is asserted to hit
EXACTLY ONCE in the source, so a drifted source fails loudly instead of silently patching the wrong place. The
source script itself is never touched (read-only). v7 patches v5 directly (not v6's own output file), reusing
v6's overall mechanism and docstring/plumbing/argparse pattern (builder_G6/make_glacial_v6.py), but replacing v6's
single pre-profile trunk/deep/width MERGE with the three v7 changes below.

v7 adds the same opt-in as v6: --control <path to control_design.npz> [--control-set "k=v;k=v"]. Without --control,
every line of v5's own logic executes completely unchanged (every inserted block is gated by `if a.control:` /
`if v7ctrl is not None:`, and neither `trunk` nor `deep` -- v5's own native trunk/overdeepening arrays -- is ever
reassigned by this patch), so the null path is v5 bit-exact BY CONSTRUCTION; the run-time proof (np.array_equal on
a real window) still verifies this, not just asserts it.

THE THREE v7 CHANGES (plan r2 Sec4.1c, dispositions decided by the integrator after the v6 acceptance run):

1. Gap #1 (overlap rule, "a control cell with a shallow target can erase a deeper native carve through the same
   pixel"): v6 merged trunk/deep/width BEFORE v5's own U-trough profiler ran once on the union. v7 instead runs
   the UNCHANGED profiler TWICE -- once with v5's native trunk/floor/width only (bit-identical to the no-control
   path by construction), once with the control trunk/floor/width only -- and takes the elementwise (pointwise)
   MIN of the two resulting surfaces. Both calls are only-lowering (>= nothing but zD downward) by construction
   (see _v7_profile below), so the min is still only-lowering and every v5 gate that checks "only_lowering" holds
   trivially; a cell near a deep native trough now keeps that benefit even where a nearby control trunk cell's
   own nearest-point lookup would otherwise have picked a shallower target. This is the literal mechanism named in
   the brief (not an "equivalent cheaper formulation"), so no separate equivalence proof is needed -- the min IS
   how it is computed.
2. Gap #2 (the ±30% denominator where v5's native 0.35-of-local-relief cap binds; Earth fjords cut 70-80% of
   local relief): control trunk floors are capped at `control_rcap` [PROPOSED 0.7] x the local 10-km relief, a
   SEPARATE constant from v5's own native-trunk cap (rcc = fjord_rcap for family 8/17 cells, else 0.35, untouched
   by this patch -- v7 never reads or modifies rcc, so the native path's relief_cap math is identically v5's own).
   Binding events are counted and reported per dense design-centreline point AND per named station (never silently
   flattened past the report).
3. Gap #3 (integrity-stage non-locality is D29's known property of the installed integrity producer, not the
   carve's -- NOT a glacial-stage fix; nothing to patch here) PLUS the one real v7-item-3 ask in the same bullet:
   monotone imposed bed. After capping, the CONTROL floor is forced non-increasing along each control feature's own
   downstream direction (a running minimum walked from the feature's upstream end to its downstream end; trunk_valley
   downstream = decreasing frac/dense-index per the design's own station labels -- frac 0 is the "mouth"; tributary_
   valley downstream = increasing frac/dense-index -- frac 1 is the "junction", the tributary's own mouth-equivalent.
   This fixed per-kind direction is the SAME narrow [PROPOSED] contract as the kind->prefix map below, not a general
   schema). Where this lowers a capped cell further, the delta is reported (count, p50/max, a coarse volume estimate)
   as `mono_extra_m` / `mono_extra_volume_km3_approx`; the correction itself is bounded by `mono_max_extra_m`
   [PROPOSED 50] so it cannot deepen a cell without limit even if the monotone walk would otherwise demand it, and
   any uphill step still remaining after that bound is counted and reported as `residual_uphill_steps` (never
   silently accepted as monotone when it is not).

--control-set keys [ALL PROPOSED, tuning levers only, no gate affected; <= 2 tuning attempts per the brief]:
  depth_mode=design        (only mode built; anything else refuses loudly rather than silently doing something else)
  dmax_frac=<float>        global multiplier on the design's floor DEPTH
  wmax_frac=<float>        global multiplier on the design's HALF-WIDTH
  control_rcap=<float>     [PROPOSED 0.7] v7 item 2: the control-only relief cap fraction
  mono_max_extra_m=<float> [PROPOSED 50]  v7 item 3: the ceiling on how much the monotonicity walk may deepen a
                           cell beyond its own control_rcap cap
"""
import sys
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_glacial_v5.py")
OUT = Path(__file__).parent / "l3_glacial_v7.py"


def replace_once(src: str, old: str, new: str, label: str) -> str:
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"REFUSED: anchor for {label!r} matched {n} times (expected exactly 1). Source may have drifted.")
    return src.replace(old, new, 1)


def main():
    src = SRC.read_text(encoding="utf-8")
    orig_len = len(src)

    # ---- 0. docstring header: record the v7 derivation --------------------------------------------------------
    src = replace_once(
        src,
        'l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band',
        'l3_glacial_v7.py (2026-10-04, builder_G7; S13 plan r2 Sec4.1c -- the ONE fix round on v6\'s three gaps) -- v5 + one\n'
        'opt-in: --control <control_design.npz> [--control-set "k=v;..."]. v7 keeps v6\'s mechanism (the control graph\'s\n'
        'trunk+tributary centrelines join the glaciated-trunk carving) but fixes three things v6\'s acceptance run found:\n'
        '(1) the U-trough profiler now runs TWICE -- native trunk only, control trunk only -- and the two surfaces are\n'
        'combined by a POINTWISE MIN (not a pre-profile trunk/floor merge), so a control cell with a shallow target can\n'
        'no longer erase a deeper native carve nearby; (2) control trunk floors get their OWN relief cap, --control-set\n'
        'control_rcap [PROPOSED 0.7], separate from v5\'s native 0.35/fjord_rcap cap; (3) the capped control floor is\n'
        'made monotone (a running minimum) along each control feature\'s own downstream direction, bounded by\n'
        '--control-set mono_max_extra_m [PROPOSED 50], with any residual uphill step reported, not hidden. v5\'s own\n'
        'U-trough profiler, overdeepening-relief cap, hanging-tributary behaviour, cirques, infill and gates otherwise\n'
        'run completely UNCHANGED. Divides are NOT handled here (Stage C\'s z_target matter, per the plan). Writes\n'
        '<out>/control_carve_report.json (schema v2) when --control is given. Without --control every line of v5 runs\n'
        'unchanged -- the null path is v5 bit-exact (proven on a real window, not assumed; neither `trunk` nor `deep`,\n'
        'v5\'s own native arrays, is ever reassigned by this patch).\n'
        'l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band',
        "docstring header",
    )
    src = replace_once(
        src,
        'Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.',
        'Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.\n'
        'v7 (--control given) additionally writes control_carve_report.json (schema v2: per-feature and per-station\n'
        'relief-cap bindings, monotonicity corrections and residual uphill steps, corridor cell counts, the Gap #1\n'
        'pointwise-min cell counts).',
        "docstring outputs line",
    )

    # ---- 0b. workspace plumbing (NOT part of the control mechanism): this copy of the script lives outside
    # scripts/, so the file-relative PROJECT root (Path(__file__).resolve().parents[3]) is wrong here. Honour
    # CEAROI_PROJECT if set (as builder_G6's/builder_V42's runner already sets it), else fall back to v5's original
    # file-relative computation unchanged -- so once installed to scripts/ (no env var set) this is a no-op and
    # production behaviour is identical to v5.
    src = replace_once(
        src,
        'PROJECT = Path(__file__).resolve().parents[3]',
        'import os as _os\n'
        'PROJECT = Path(_os.environ["CEAROI_PROJECT"]) if _os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]',
        "PROJECT root (workspace plumbing, not the control mechanism)",
    )

    # ---- 1. argparse: --control / --control-set ----------------------------------------------------------------
    src = replace_once(
        src,
        'ap.add_argument("--cirques", default="v1", choices=("v1", "open"), help="v5: open = amphitheatres at existing valley heads, open downslope")\n'
        '    a = ap.parse_args()',
        'ap.add_argument("--cirques", default="v1", choices=("v1", "open"), help="v5: open = amphitheatres at existing valley heads, open downslope")\n'
        '    ap.add_argument("--control", default="", help="v7: path to a control_design.npz (plan Sec4.1c) -- its trunk+tributary centrelines join the glaciated trunk network via a post-profile pointwise min; without it, v5 bit-exact")\n'
        '    ap.add_argument("--control-set", default="", help="v7: PROPOSED tuning keys, semicolon-separated, e.g. depth_mode=design;dmax_frac=1.0;wmax_frac=1.0;control_rcap=0.7;mono_max_extra_m=50")\n'
        '    a = ap.parse_args()',
        "argparse additions",
    )

    # ---- 2. the control merge (v7: build ctrl_trunk/floor_ctrl/ctrl_wkm_full ONLY -- native trunk/deep untouched) --
    control_block = '''# ---- v7 control-graph build (plan r2 Sec4.1c) -- builds ctrl_trunk/floor_ctrl/ctrl_wkm_full for the SEPARATE
    # control-only profiler call below; v5's own `trunk`/`deep` (native) are never reassigned by this block.
    v7ctrl = None
    _v7_feat_dense = {}
    _v7_feat_stations = {}
    ctrl_trunk = np.zeros((H, W), bool)
    floor_ctrl = None
    ctrl_wkm_full = None
    cdesign_feat_floor = {}
    if a.control:
        ctrl_path = Path(a.control)
        json_path = ctrl_path.with_suffix(".json")
        cdz = np.load(ctrl_path)
        cdesign = json.loads(json_path.read_text(encoding="utf-8"))
        cset = {}
        for kv in (a.control_set or "").split(";"):
            kv = kv.strip()
            if not kv:
                continue
            k_, v_ = kv.split("=", 1)
            cset[k_.strip()] = v_.strip()
        depth_mode = cset.get("depth_mode", "design")
        if depth_mode != "design":
            raise SystemExit(f"REFUSED: --control-set depth_mode={depth_mode!r} is not implemented ([PROPOSED] contract: only 'design' is built)")
        dmax_frac = float(cset.get("dmax_frac", "1.0"))
        wmax_frac = float(cset.get("wmax_frac", "1.0"))
        control_rcap = float(cset.get("control_rcap", "0.7"))           # v7 item 2: the control-only relief cap
        mono_max_extra_m = float(cset.get("mono_max_extra_m", "50"))    # v7 item 3: the monotonicity-correction ceiling
        # [PROPOSED] v7's narrow control contract (unchanged from v6): one trunk_valley + one tributary_valley feature,
        # matched to the npz's trunk_*/trib_* dense arrays by this fixed map; divide_segment is skipped (divides stay
        # Stage C's z_target matter, plan Sec4.1b/4.1c).
        KIND_TO_NPZ_PREFIX = {"trunk_valley": "trunk", "tributary_valley": "trib"}
        # [PROPOSED] downstream-walk direction per kind, for the v7 monotonicity rule: the dense arrays are stored in
        # INCREASING frac order by construction (frac=0 first). A trunk_valley's frac=0 station is its MOUTH
        # (downstream-most, per control_design.json's own station labels) -> downstream = DECREASING index. A
        # tributary_valley's frac=1 station is its JUNCTION (where it meets the trunk, its own downstream-most point)
        # -> downstream = INCREASING index. Fixed per-kind rule, same narrow contract as the kind map above.
        DOWNSTREAM_REVERSED = {"trunk_valley": True, "tributary_valley": False}
        sigma_px = 30.0 / step   # [PROPOSED] reuse the driver's own UPL_BG_KM = 30 km background scale, on zD (Stage D / pre-carve), not z_start
        local_upland_D = ndimage.gaussian_filter(zD, sigma=sigma_px, mode="nearest")
        cap_field = control_rcap * relief10   # v7 item 2: control's OWN cap, NOT v5's native rcc (fjord 0.5 / else 0.35)
        ctrl_feat_id = np.zeros((H, W), np.uint8)
        floor_sum = np.zeros((H, W), np.float64); floor_cnt = np.zeros((H, W), np.int32)
        wkm_sum = np.zeros((H, W), np.float64); wkm_cnt = np.zeros((H, W), np.int32)
        feats_seen = []
        feat_reports = {}
        for feat in cdesign["features"]:
            kind = feat.get("kind")
            if kind not in KIND_TO_NPZ_PREFIX:
                continue
            fid = feat["id"]; prefix = KIND_TO_NPZ_PREFIX[kind]
            cy = np.asarray(cdz[f"{prefix}_centre_y"], np.float64) - y0w
            cx = np.asarray(cdz[f"{prefix}_centre_x"], np.float64) - x0w
            cf = np.asarray(cdz[f"{prefix}_centre_frac"], np.float64)
            st = feat["stations"]
            st_frac = np.array([s_["frac"] for s_ in st], np.float64)
            st_w = np.array([s_["width_km"] for s_ in st], np.float64)
            order = np.argsort(st_frac)
            w_dense = np.interp(cf, st_frac[order], st_w[order]) * wmax_frac
            fdepth = float(feat["floor_depth_m_below_local_upland"]) * dmax_frac
            cdesign_feat_floor[fid] = fdepth
            code = 1 if prefix == "trunk" else 2
            n_dense = len(cf)
            iy_ = np.clip(np.round(cy).astype(np.int64), 0, H - 1)
            ix_ = np.clip(np.round(cx).astype(np.int64), 0, W - 1)
            upl_here = local_upland_D[iy_, ix_]
            zD_here = zD[iy_, ix_]
            ftarget_raw = upl_here - fdepth
            deep_raw = np.maximum(zD_here - ftarget_raw, 0.0)                     # only ever lowers (per dense point)
            cap_here = cap_field[iy_, ix_]
            cap_bound_raw = deep_raw > (cap_here + 1e-6)                          # v7 item 2
            deep_capped = np.minimum(deep_raw, cap_here)
            floor_capped = zD_here - deep_capped
            # ---- v7 item 3: monotone imposed bed, running minimum of FLOOR in the feature's OWN downstream order ----
            idx_all = np.arange(n_dense)
            ds_order = idx_all[::-1] if DOWNSTREAM_REVERSED[kind] else idx_all
            floor_mono = floor_capped.copy()
            run_min = np.inf
            for k_ in ds_order:
                if floor_capped[k_] < run_min:
                    run_min = floor_capped[k_]
                floor_mono[k_] = run_min
            extra_m = floor_capped - floor_mono                                    # >= 0: monotonicity's extra lowering
            deep_mono = zD_here - floor_mono
            cap_allow = cap_here + mono_max_extra_m
            mono_bound_hit = deep_mono > (cap_allow + 1e-6)
            deep_final = np.minimum(deep_mono, cap_allow)
            floor_final = zD_here - deep_final
            seq = floor_final[ds_order]                      # walking downstream: should be non-increasing
            step_diff = np.diff(seq)
            residual_uphill_n = int((step_diff > 0.01).sum())
            residual_uphill_max_m = round(float(step_diff.max()), 2) if step_diff.size else 0.0
            np.add.at(floor_sum, (iy_, ix_), floor_final)
            np.add.at(floor_cnt, (iy_, ix_), 1)
            np.add.at(wkm_sum, (iy_, ix_), w_dense)
            np.add.at(wkm_cnt, (iy_, ix_), 1)
            ctrl_feat_id[iy_, ix_] = code
            ctrl_trunk[iy_, ix_] = True
            feats_seen.append(fid)
            _v7_feat_dense[fid] = dict(cy=cy, cx=cx, cf=cf, floor_final=floor_final, extra_m=extra_m,
                                        cap_bound_raw=cap_bound_raw, mono_bound_hit=mono_bound_hit)
            _v7_feat_stations[fid] = st
            mono_touched = extra_m > 0.01
            feat_reports[fid] = dict(
                kind=kind, n_dense=n_dense, design_floor_depth_m=fdepth,
                relief_cap_bind_dense_pts=int(cap_bound_raw.sum()),
                mono_deepened_dense_pts=int(mono_touched.sum()),
                mono_extra_m_p50=round(float(np.median(extra_m[mono_touched])), 2) if mono_touched.any() else 0.0,
                mono_extra_m_max=round(float(extra_m.max()), 2),
                mono_bound_hit_dense_pts=int(mono_bound_hit.sum()),
                residual_uphill_steps=residual_uphill_n, residual_uphill_max_m=residual_uphill_max_m,
                # [PROPOSED] coarse order-of-magnitude volume estimate ("report that volume separately"): extra depth x
                # the station-interpolated width x the per-sample arc length (feature length / dense-point count); a
                # rectangular-prism approximation along the centreline, not a true cross-section integral.
                mono_extra_volume_km3_approx=round(float(np.sum(extra_m * w_dense) * (feat.get("length_km_measured", 0.0) / max(n_dense, 1)) / 1000.0), 6),
            )
        ctrl_trunk &= sculpt   # v5's own rules: confined to the sculpt domain (protect/lone/outside-domain already excluded there)
        ctrl_feat_id[~ctrl_trunk] = 0
        floor_cnt_s = np.maximum(floor_cnt, 1); wkm_cnt_s = np.maximum(wkm_cnt, 1)
        ctrl_floor_avg = floor_sum / floor_cnt_s          # per-pixel average of the FINAL (capped + mono-bounded) dense floors
        ctrl_wkm_full = wkm_sum / wkm_cnt_s
        floor_ctrl = np.where(ctrl_trunk, ctrl_floor_avg, np.nan)
        floor_ctrl = np.where(ctrl_trunk & (floor_ctrl < 1.0), np.minimum(zD, 1.0), floor_ctrl)   # same small-value clamp v5 applies to its own floor
        deep_ctrl_report = np.where(ctrl_trunk, np.maximum(zD - floor_ctrl, 0.0), 0.0)
        cap_bind_px_approx = ctrl_trunk & (deep_ctrl_report > cap_field + 1e-6)   # approximate (post pixel-averaging); the dense/station counts above are exact
        v7ctrl = dict(
            schema="cearoi_s13_control_carve_report_v2",
            control_npz=ctrl_path.name, control_json=json_path.name, features=feats_seen,
            depth_mode=depth_mode, dmax_frac=dmax_frac, wmax_frac=wmax_frac, control_rcap=control_rcap,
            mono_max_extra_m=mono_max_extra_m, local_upland_sigma_km=30.0,
            ctrl_trunk_px=int(ctrl_trunk.sum()),
            ctrl_trunk_px_by_feature={"trunk": int((ctrl_feat_id == 1).sum()), "tributary": int((ctrl_feat_id == 2).sum())},
            relief_cap_bind_px_approx=int(cap_bind_px_approx.sum()),
            by_feature=feat_reports,
        )
    floor = np.where(trunk, zD - deep, np.nan)'''
    src = replace_once(src, 'floor = np.where(trunk, zD - deep, np.nan)', control_block, "control build block")

    # ---- 3. section 4 (U-troughs): run the UNCHANGED profiler twice (native-only, control-only), pointwise min ----
    old_section4 = (
        '    # ---- 4 U-troughs\n'
        '    z = zD.copy()\n'
        '    if trunk.any():\n'
        '        _, (iy, ix) = ndimage.distance_transform_edt(~trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)\n'
        '        Yg, Xg = np.indices((H, W))\n'
        '        dist = np.hypot((Yg - iy) * gyy_l, (Xg - ix) * gxx_l)            # local metric (km)\n'
        '        del Yg, Xg\n'
        '        wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))\n'
        '        if taper is not None:\n'
        '            wkm = wkm * (0.4 + 0.6 * taper)              # v5: the trough narrows to its terminus\n'
        '        wn = wkm[iy, ix]\n'
        '        near = sculpt & (dist < wn)\n'
        '        ny, nx_ = np.nonzero(near)\n'
        '        f = floor[iy[ny, nx_], ix[ny, nx_]]\n'
        '        t = dist[ny, nx_] / wn[ny, nx_]\n'
        '        zc = z[ny, nx_]\n'
        '        prof = np.clip((t - FF) / (1.0 - FF), 0.0, 1.0)\n'
        '        zn = np.where(zc > f, f + (zc - f) * prof, zc)\n'
        '        z[ny, nx_] = np.minimum(zc, zn)\n'
        '        z[trunk] = np.minimum(z[trunk], floor[trunk])\n'
        '        del dist, iy, ix, wn\n'
    )
    new_section4 = '''    # ---- 4 U-troughs
    def _v7_profile(trunk_, floor_, wkm_field_):
        # the SAME per-cell nearest-trunk profiling v5 has always run (lines unchanged, only renamed to locals),
        # generalized to take its own trunk/floor/width fields as parameters so v7 can run it twice (native-only,
        # control-only) and combine by pointwise min (plan r2 Sec4.1c item 1 -- the Gap #1 fix: POST-PROFILE min,
        # not a pre-profile floor/trunk merge). Always only-lowering relative to zD, by construction.
        z_ = zD.copy()
        if trunk_.any():
            _, (iy_p, ix_p) = ndimage.distance_transform_edt(~trunk_, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
            Yg_p, Xg_p = np.indices((H, W))
            dist_p = np.hypot((Yg_p - iy_p) * gyy_l, (Xg_p - ix_p) * gxx_l)            # local metric (km)
            del Yg_p, Xg_p
            wn_p = wkm_field_[iy_p, ix_p]
            near_p = sculpt & (dist_p < wn_p)
            ny_p, nx_p = np.nonzero(near_p)
            f_p = floor_[iy_p[ny_p, nx_p], ix_p[ny_p, nx_p]]
            t_p = dist_p[ny_p, nx_p] / wn_p[ny_p, nx_p]
            zc_p = z_[ny_p, nx_p]
            prof_p = np.clip((t_p - FF) / (1.0 - FF), 0.0, 1.0)
            zn_p = np.where(zc_p > f_p, f_p + (zc_p - f_p) * prof_p, zc_p)
            z_[ny_p, nx_p] = np.minimum(zc_p, zn_p)
            z_[trunk_] = np.minimum(z_[trunk_], floor_[trunk_])
            del dist_p, iy_p, ix_p, wn_p
        return z_
    wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))
    if taper is not None:
        wkm = wkm * (0.4 + 0.6 * taper)              # v5: the trough narrows to its terminus
    z = _v7_profile(trunk, floor, wkm)
    if v7ctrl is not None:
        z_ctrl_only = _v7_profile(ctrl_trunk, floor_ctrl, ctrl_wkm_full)
        v7ctrl["gap1_pointwise_min_cells_native_deeper_kept"] = int((z_ctrl_only > z + 1e-6).sum())
        v7ctrl["gap1_pointwise_min_cells_control_deeper_taken"] = int((z_ctrl_only < z - 1e-6).sum())
        z = np.minimum(z, z_ctrl_only)
'''
    src = replace_once(src, old_section4, new_section4, "section 4 U-troughs (dual profile + pointwise min)")

    # ---- 4. corridor stats + per-station table, right before v5's section 5 comment --------------------------
    corridor_block = '''    if v7ctrl is not None:
        if ctrl_trunk.any():
            _, (ciy, cix) = ndimage.distance_transform_edt(~ctrl_trunk, sampling=(float(np.median(gyy_l)), float(np.median(gxx_l))), return_indices=True)
            Yg_c, Xg_c = np.indices((H, W))
            cdist = np.hypot((Yg_c - ciy) * gyy_l, (Xg_c - cix) * gxx_l)
            del Yg_c, Xg_c
            cwn = ctrl_wkm_full[ciy, cix]
            ctrl_corridor = sculpt & (cdist < cwn)
            nearest_feat = ctrl_feat_id[ciy, cix]
            v7ctrl["corridor_px"] = int(ctrl_corridor.sum())
            v7ctrl["corridor_px_by_feature"] = {"trunk": int((ctrl_corridor & (nearest_feat == 1)).sum()),
                                                 "tributary": int((ctrl_corridor & (nearest_feat == 2)).sum())}
            v7ctrl["corridor_lowered_px"] = int((ctrl_corridor & (z < zD - 1e-6)).sum())
            del ciy, cix, cdist, cwn, nearest_feat
        else:
            v7ctrl["corridor_px"] = 0
            v7ctrl["corridor_px_by_feature"] = {"trunk": 0, "tributary": 0}
            v7ctrl["corridor_lowered_px"] = 0
        stations_out = {}
        for fid_, dense_ in _v7_feat_dense.items():
            for st_ in _v7_feat_stations[fid_]:
                j_ = int(np.argmin(np.abs(dense_["cf"] - st_["frac"])))
                sy_, sx_ = int(round(dense_["cy"][j_])), int(round(dense_["cx"][j_]))
                sy_ = min(max(sy_, 0), H - 1); sx_ = min(max(sx_, 0), W - 1)
                fl_ = float(floor_ctrl[sy_, sx_])
                stations_out[f"{fid_}:{st_['label']}"] = dict(
                    frac=st_["frac"], y_local=sy_, x_local=sx_,
                    design_width_km=st_["width_km"], imposed_width_km=round(float(ctrl_wkm_full[sy_, sx_]), 3),
                    design_floor_depth_m=cdesign_feat_floor.get(fid_),
                    floor_final_dense_m=round(float(dense_["floor_final"][j_]), 1),
                    mono_extra_m=round(float(dense_["extra_m"][j_]), 2),
                    cap_bound_raw=bool(dense_["cap_bound_raw"][j_]),
                    mono_bound_hit=bool(dense_["mono_bound_hit"][j_]),
                    imposed_floor_px_m=(round(fl_, 1) if np.isfinite(fl_) else None),
                    pre_carve_z_m=round(float(zD[sy_, sx_]), 1), local_upland_D_m=round(float(local_upland_D[sy_, sx_]), 1),
                )
        v7ctrl["stations"] = stations_out
    # ---- 5 cirques at the heads'''
    src = replace_once(src, '    # ---- 5 cirques at the heads', corridor_block, "corridor stats + station table")

    # ---- 5. carry v7ctrl into report.json, and write control_carve_report.json --------------------------------
    src = replace_once(
        src,
        'out.mkdir(parents=True)',
        'if v7ctrl is not None:\n'
        '        rep["v7"] = v7ctrl\n'
        '    out.mkdir(parents=True)',
        "report.json v7 key",
    )
    src = replace_once(
        src,
        '(out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")',
        '(out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n'
        '    if v7ctrl is not None:\n'
        '        (out / "control_carve_report.json").write_text(json.dumps(v7ctrl, indent=1), encoding="utf-8")',
        "control_carve_report.json write",
    )

    assert len(src) > orig_len, "patch produced no growth -- something is wrong"
    OUT.write_text(src, encoding="utf-8")
    print(f"wrote {OUT} ({len(src)} bytes, source {orig_len} bytes)")


if __name__ == "__main__":
    main()
