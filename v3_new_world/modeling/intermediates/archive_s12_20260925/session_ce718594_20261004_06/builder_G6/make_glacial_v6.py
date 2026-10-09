"""Patcher: l3_glacial_v5.py -> l3_glacial_v6.py (plan r2 Sec4.1b, the control-graph trough carve).

Targeted string replacements on a COPY of the installed l3_glacial_v5.py; each replacement is asserted to hit
EXACTLY ONCE in the source, so a drifted source fails loudly instead of silently patching the wrong place. The
source script itself is never touched (read-only).

v6 adds one opt-in: --control <path to control_design.npz> [--control-set "k=v;k=v"]. Without --control, every
line of v5's own logic executes completely unchanged (every inserted block is gated by `if a.control:` /
`if v6ctrl is not None:`), so the null path is v5 bit-exact by construction; the run-time proof (np.array_equal
on a real window) still verifies this.

Mechanism (plan r2 Sec4.1b -- the pivot from driver v42 to the glacial stage):
  1. The control npz's trunk + tributary dense centreline samples (native pixel coords, global/absolute) are
     converted to this window's local coordinates and rasterized onto the Stage D output's grid, masked to v5's
     OWN sculpt domain (so protected cells, lone summits and outside-domain cells are excluded by construction,
     the same gates v5 already enforces -- no new exclusion rule invented).
  2. Per rasterized centreline cell: the design's per-station half-width (km) is linearly interpolated by
     arc-length fraction; the design's floor depth (constant per feature) is read below a LOCAL UPLAND
     background of the Stage D (pre-carve) surface zD, Gaussian-smoothed at the driver's own UPL_BG_KM = 30 km
     scale [PROPOSED -- the same background scale proof 1 reused, now applied to zD rather than z_start, because
     the glacial stage carves FROM zD].
  3. These control cells are ADDED to v5's own glaciated-trunk boolean (`trunk`) regardless of acc_g. Where a
     control cell coincides with a v5-selected (acc_g) trunk cell, the DEEPER floor (= larger depth) and the
     WIDER half-width are taken (a plain np.maximum on each field, since both fields are zero/absent outside
     their own trunk set by construction).
  4. v5's OWN relief cap (<= rcap x local 10-km relief; rcap = the fjord value a.fjord_rcap in the fjord family,
     else 0.35) is applied to the control's imposed depth exactly as v5 applies it to its own, and binding events
     are counted and reported (control_carve_report.json), never silently flattened past the report.
  5. v5's own U-trough profiler (nearest-trunk-cell distance transform, per-cell floor/width lookup, only-
     lowering re-profile) then runs completely unchanged, now reading the merged trunk/floor/width fields. This
     is why tributary hanging, cirques (opt-in), infill and every gate are untouched: they are the SAME code
     v5 already runs, just fed a trunk set extended by the control graph.
  6. A narrow [PROPOSED] contract for this build only: the control json's "features" list is read for
     kind in {"trunk_valley","tributary_valley"} (one of each), matched to the npz's "trunk_*"/"trib_*" dense
     arrays by that fixed kind->prefix map; "divide_segment" is skipped (plan Sec4.1b: divides stay a Stage C
     z_target matter, not the glacial stage's). This is NOT the general multi-feature Sec4.2 schema -- it is
     exactly what proof 1's control_design.npz/.json pair needs, named explicitly so a future generalization is
     a deliberate decision, not an accident of this patch.

--control-set keys [ALL PROPOSED, tuning levers only, no gate affected]:
  depth_mode=design   (only mode built; anything else refuses loudly rather than silently doing something else)
  dmax_frac=<float>   global multiplier on the design's floor DEPTH (<=2 tuning attempts allowed by the brief)
  wmax_frac=<float>   global multiplier on the design's HALF-WIDTH
"""
import sys
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_glacial_v5.py")
OUT = Path(__file__).parent / "l3_glacial_v6.py"


def replace_once(src: str, old: str, new: str, label: str) -> str:
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"REFUSED: anchor for {label!r} matched {n} times (expected exactly 1). Source may have drifted.")
    return src.replace(old, new, 1)


def main():
    src = SRC.read_text(encoding="utf-8")
    orig_len = len(src)

    # ---- 0. docstring header: record the v6 derivation --------------------------------------------------------
    src = replace_once(
        src,
        'l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band',
        'l3_glacial_v6.py (2026-10-04, builder_G6; S13 plan r2 Sec4.1b -- the control-graph trough carve, the mechanism pivot off\n'
        'driver v42) -- v5 + one opt-in: --control <control_design.npz> [--control-set "k=v;..."]. The control graph\'s trunk +\n'
        'tributary dense centrelines are added to the glaciated-trunk network regardless of acc_g, each with its own per-cell\n'
        'half-width/floor-depth interpolated from the design\'s stations; v5\'s own U-trough profiler, overdeepening-relief cap,\n'
        'hanging-tributary behaviour, cirques, infill and gates then run completely UNCHANGED on the merged trunk set. Where a\n'
        'control cell coincides with v5\'s own acc_g-selected trunk, the deeper floor and wider half-width win. Divides are NOT\n'
        'handled here (Stage C\'s z_target matter, per the plan). Writes <out>/control_carve_report.json when --control is given.\n'
        'Without --control every line of v5 runs unchanged -- the null path is v5 bit-exact (proven on a real window, not assumed).\n'
        'l3_glacial_v5.py (2026-10-01, agent_K; Stage H, R112-2 / ADQ-162) -- v4 + three opt-in world-island options: --ice-limit-band',
        "docstring header",
    )
    src = replace_once(
        src,
        'Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.',
        'Outputs <slug>_glacial.npy (heights), <slug>_glacial_touched.npy (bool), candidates.json, report.json, plate.\n'
        'v6 (--control given) additionally writes control_carve_report.json (per-station imposed width/floor, relief-cap\n'
        'bindings, corridor cell counts, overlap share with v5\'s own trunk selection).',
        "docstring outputs line",
    )

    # ---- 0b. workspace plumbing (NOT part of the control mechanism): this copy of the script lives outside
    # scripts/, so the file-relative PROJECT root (Path(__file__).resolve().parents[3]) is wrong here. Honour
    # CEAROI_PROJECT if set (as builder_V42's runner already sets it), else fall back to v5's original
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
        '    ap.add_argument("--control", default="", help="v6: path to a control_design.npz (plan Sec4.1b) -- its trunk+tributary centrelines join the glaciated trunk network; without it, v5 bit-exact")\n'
        '    ap.add_argument("--control-set", default="", help="v6: PROPOSED tuning keys, semicolon-separated, e.g. depth_mode=design;dmax_frac=1.0;wmax_frac=1.0")\n'
        '    a = ap.parse_args()',
        "argparse additions",
    )

    # ---- 2. keep rcc alive past the overdeepening block (v6 reuses it for the relief cap on control cells) -----
    src = replace_once(src, 'del g0c, gmc, rcc', 'del g0c, gmc', "keep rcc alive")

    # ---- 3. the control merge: trunk + deep, right before v5's own floor computation ---------------------------
    control_block = '''# ---- v6 control-graph merge (plan r2 Sec4.1b) --------------------------------------------------------------
    v6ctrl = None
    _v6_feat_dense = {}
    _v6_feat_stations = {}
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
        # [PROPOSED] v6's narrow control contract (not the general Sec4.2 schema): one trunk_valley + one
        # tributary_valley feature, matched to the npz's trunk_*/trib_* dense arrays by this fixed map;
        # divide_segment is skipped (divides stay Stage C's z_target matter, plan Sec4.1b).
        KIND_TO_NPZ_PREFIX = {"trunk_valley": "trunk", "tributary_valley": "trib"}
        sigma_px = 30.0 / step   # [PROPOSED] reuse the driver's own UPL_BG_KM = 30 km background scale, on zD (Stage D / pre-carve), not z_start
        local_upland_D = ndimage.gaussian_filter(zD, sigma=sigma_px, mode="nearest")
        ctrl_trunk = np.zeros((H, W), bool)
        ctrl_feat_id = np.zeros((H, W), np.uint8)
        floor_sum = np.zeros((H, W), np.float64); floor_cnt = np.zeros((H, W), np.int32)
        wkm_sum = np.zeros((H, W), np.float64); wkm_cnt = np.zeros((H, W), np.int32)
        feats_seen = []
        cdesign_feat_floor = {}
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
            iy_ = np.clip(np.round(cy).astype(np.int64), 0, H - 1)
            ix_ = np.clip(np.round(cx).astype(np.int64), 0, W - 1)
            upl_here = local_upland_D[iy_, ix_]
            ftarget = upl_here - fdepth
            np.add.at(floor_sum, (iy_, ix_), ftarget)
            np.add.at(floor_cnt, (iy_, ix_), 1)
            np.add.at(wkm_sum, (iy_, ix_), w_dense)
            np.add.at(wkm_cnt, (iy_, ix_), 1)
            ctrl_feat_id[iy_, ix_] = code
            ctrl_trunk[iy_, ix_] = True
            feats_seen.append(fid)
            _v6_feat_dense[fid] = dict(cy=cy, cx=cx, cf=cf)
            _v6_feat_stations[fid] = st
        ctrl_trunk &= sculpt   # v5's own rules: confined to the sculpt domain (protect/lone/outside-domain already excluded there)
        ctrl_feat_id[~ctrl_trunk] = 0
        floor_cnt_s = np.maximum(floor_cnt, 1); wkm_cnt_s = np.maximum(wkm_cnt, 1)
        ctrl_floor_target = floor_sum / floor_cnt_s
        ctrl_wkm_full = wkm_sum / wkm_cnt_s
        deep_ctrl_raw = np.where(ctrl_trunk, np.maximum(zD - ctrl_floor_target, 0.0), 0.0)   # only ever lowers
        cap = rcc * relief10
        cap_bind = ctrl_trunk & (deep_ctrl_raw > cap + 1e-6)
        deep_ctrl = np.minimum(deep_ctrl_raw, cap)
        trunk_native = trunk.copy()
        overlap = ctrl_trunk & trunk_native
        v6ctrl = dict(
            schema="cearoi_s13_control_carve_report_v1",
            control_npz=ctrl_path.name, control_json=json_path.name, features=feats_seen,
            depth_mode=depth_mode, dmax_frac=dmax_frac, wmax_frac=wmax_frac, local_upland_sigma_km=30.0,
            ctrl_trunk_px=int(ctrl_trunk.sum()),
            ctrl_trunk_px_by_feature={"trunk": int((ctrl_feat_id == 1).sum()), "tributary": int((ctrl_feat_id == 2).sum())},
            overlap_px=int(overlap.sum()),
            overlap_share_of_control=round(float(overlap.sum()) / float(ctrl_trunk.sum()), 4) if ctrl_trunk.any() else None,
            relief_cap_bind_px=int(cap_bind.sum()),
            relief_cap_bind_px_by_feature={"trunk": int((cap_bind & (ctrl_feat_id == 1)).sum()), "tributary": int((cap_bind & (ctrl_feat_id == 2)).sum())},
            relief_cap_shortfall_m_max=round(float((deep_ctrl_raw - cap)[cap_bind].max()), 1) if cap_bind.any() else 0.0,
        )
        deep = np.maximum(deep, deep_ctrl)
        trunk = trunk | ctrl_trunk
    floor = np.where(trunk, zD - deep, np.nan)'''
    src = replace_once(src, 'floor = np.where(trunk, zD - deep, np.nan)', control_block, "control trunk/deep merge")

    # ---- 4. the width merge, right where v5 computes its own wkm array -----------------------------------------
    wkm_block = (
        'wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))\n'
        '        if v6ctrl is not None:\n'
        '            wkm = np.where(ctrl_trunk, np.maximum(wkm, ctrl_wkm_full), wkm)'
    )
    src = replace_once(
        src,
        'wkm = np.where(fjf, np.minimum(a.fjord_wmax, a.fjord_w0 * ratio ** 0.3), np.minimum(W_MAX, W0 * ratio ** 0.3))',
        wkm_block,
        "width merge",
    )

    # ---- 5. corridor stats + per-station table, right before v5 frees iy/ix/wn --------------------------------
    corridor_block = '''if v6ctrl is not None:
            nearest_is_ctrl = ctrl_trunk[iy, ix]
            nearest_feat = ctrl_feat_id[iy, ix]
            ctrl_corridor = near & nearest_is_ctrl
            v6ctrl["corridor_px"] = int(ctrl_corridor.sum())
            v6ctrl["corridor_px_by_feature"] = {"trunk": int((ctrl_corridor & (nearest_feat == 1)).sum()),
                                                 "tributary": int((ctrl_corridor & (nearest_feat == 2)).sum())}
            v6ctrl["corridor_lowered_px"] = int((ctrl_corridor & (z < zD - 1e-6)).sum())
            stations_out = {}
            for fid, dense in _v6_feat_dense.items():
                for st in _v6_feat_stations[fid]:
                    j = int(np.argmin(np.abs(dense["cf"] - st["frac"])))
                    sy, sx = int(round(dense["cy"][j])), int(round(dense["cx"][j]))
                    sy = min(max(sy, 0), H - 1); sx = min(max(sx, 0), W - 1)
                    fl = float(floor[sy, sx])
                    stations_out[f"{fid}:{st['label']}"] = dict(
                        frac=st["frac"], y_local=sy, x_local=sx,
                        design_width_km=st["width_km"], imposed_width_km=round(float(wkm[sy, sx]), 3),
                        design_floor_depth_m=cdesign_feat_floor.get(fid),
                        imposed_floor_m=(round(fl, 1) if np.isfinite(fl) else None),
                        imposed_deep_m=round(float(deep[sy, sx]), 1),
                        relief_cap_bound=bool(cap_bind[sy, sx]),
                        pre_carve_z_m=round(float(zD[sy, sx]), 1), local_upland_D_m=round(float(local_upland_D[sy, sx]), 1),
                    )
            v6ctrl["stations"] = stations_out
        del dist, iy, ix, wn'''
    src = replace_once(src, 'del dist, iy, ix, wn', corridor_block, "corridor stats + station table")

    # ---- 6. carry v6ctrl into report.json, and write control_carve_report.json --------------------------------
    src = replace_once(
        src,
        'out.mkdir(parents=True)',
        'if v6ctrl is not None:\n'
        '        rep["v6"] = v6ctrl\n'
        '    out.mkdir(parents=True)',
        "report.json v6 key",
    )
    src = replace_once(
        src,
        '(out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")',
        '(out / "report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n'
        '    if v6ctrl is not None:\n'
        '        (out / "control_carve_report.json").write_text(json.dumps(v6ctrl, indent=1), encoding="utf-8")',
        "control_carve_report.json write",
    )

    assert len(src) > orig_len, "patch produced no growth -- something is wrong"
    OUT.write_text(src, encoding="utf-8")
    print(f"wrote {OUT} ({len(src)} bytes, source {orig_len} bytes)")


if __name__ == "__main__":
    main()
