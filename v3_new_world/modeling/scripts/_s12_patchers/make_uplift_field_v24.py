#!/usr/bin/env python3
r"""make_uplift_field_v24.py -- builder_D47FIX (R129/D47, the author's stamp-moat ruling
AUTHOR_RULINGS_2026-10-04_R129.md; plan CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md r2 Sec 4.1e):
l3_uplift_field_v23 -> v24 = v23 + ONE new default-OFF flag, so the NULL path (flag off) is v23 BIT-FOR-BIT.

  --stamp-base-rise [SET] (default off; bare flag or a 'key=val;...' SET string): a new pass, inserted just
  before the final savez (right after the v23 family-blend block, so it runs AFTER every upland group's
  ceiling/upl_mean/upl_peak are final):

    For every stamp cell (rng_c | lone_c, i.e. partition cls 4 or 5): find the nearest non-stamp, non-water
    cell carrying upl_type != 0 (a fjord / lone-cluster / rough-region / island-contract / canyon-plateau
    upland), within `radius` km [PROPOSED 10] (EDT over ~upland_src, sampling=(dy,dx)). Where found, its
    "base-rise" = max(ceiling - z_rec, 0) at that upland source cell (ceiling == upl_peak at every upl_type
    != 0 cell in this producer -- every upland branch sets ceiling[...] = upl_peak[...] -- so "its ceiling or
    upl_peak" are the SAME value here; the code uses `ceiling` directly and says so in the report). This rise
    is extended inward under the stamp by nearest-neighbour lookup (the same EDT's `return_indices`) and then
    a `smooth` km [PROPOSED 5] Gaussian blur, so the value fed to each stamp cell is a smoothed function of
    its nearest qualifying neighbour's rise, not a sharp per-pixel plug.

    The rise is ADDED to the stamp's zs (z_start) and, subject to the R22 absolute envelope cap, to its
    ceiling (and to lone_target, which already tracks ceiling exactly at every lone_c cell). [PROPOSED
    reading of "the existing R22 absolute envelope cap", stated plainly because the brief asks for it to be
    stated exactly: the cap is THIS PRODUCER'S OWN ceiling value at that stamp cell, snapshotted immediately
    before this pass -- i.e. exactly what lines ~511-529 already assigned (the range's tapered envelope, or a
    lone's own drawn-footprint maximum). Because rise >= 0, min(ceiling_old + rise, cap_old) == cap_old ==
    ceiling_old whenever rise > 0 under this reading: the SUMMIT target never rises past what the existing
    code already decided it should be -- only the BASE (zs) rises. This is the safe, conservative reading
    (it can never exceed an architectural decision this pipeline already made); a reading that instead frees
    some headroom (e.g. the per-range envelope BEFORE the R8/R15-4/R6-1 polar taper, or a reconstructed R22
    lone-tier number) would let summits rise too, and is flagged as an explicit open question for the
    integrator/author rather than decided here (R15-8 "decide nothing the author has not ruled").

    zs is given the FULL nominal rise (zs = zs_old + rise), then, "where zs lands within `margin` m
    [PROPOSED 100] of the (capped) ceiling, the start relief compresses toward the cap": the applied rise is
    actually min(rise, cap_old - margin - zs_old) clamped at >= 0 (never lowers a cell), so a cell never ends
    up closer than `margin` m below its own cap; when this clamp binds, the base still rises (by whatever
    headroom was left) but by less than the nominal rise -- "the relief compresses toward the cap" (R129's
    own wording). A cell with less than `margin` m of headroom BEFORE this pass (cap_old - margin < zs_old
    already) gets zero rise: a safe no-regression default, reported separately from "no upland neighbour in
    reach".

    Per stamp connected component (rng_c | lone_c, 8-connected, no speck threshold -- this producer's own
    label, independent of lib_moat_v1's >=20px speck drop): cells risen, median / max rise (m, among risen
    cells), cap-bind cells (rise > 0, so == cap_old under this reading -- reported plainly with the caveat
    above) and margin-compressed cells (the clamp actually reduced the nominal rise). Stamps with no upland
    neighbour within `radius` km: left bit-exact, counted separately ("far_no_neighbor_px" / untouched
    components).

  All other v23 fields and code paths are untouched. Flag off (--stamp-base-rise omitted) = v23 BIT-FOR-BIT
  (the whole new block is skipped; nothing it would have written is ever computed).

Null proof: this patcher runs with --check (byte-compare + sha256) and the integrator/builder asserts
np.array_equal of a v24 (flag omitted) run against v23 on the same argv (only --out differs). Every REPL
anchor occurs exactly once (asserted in build()).

    python make_uplift_field_v24.py --src l3_uplift_field_v23_src.py --out l3_uplift_field_v24.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = '"""\nl3_uplift_field_v23.py --'
HEAD_NEW = ('"""\n'
            'l3_uplift_field_v24.py -- v23 + ONE new default-OFF flag (builder_D47FIX, R129/D47, the author\'s\n'
            'stamp-moat ruling 2026-10-04; plan r2 Sec 4.1e): --stamp-base-rise [SET] -- a new pass, just before the\n'
            'final savez, after every upland group\'s ceiling/upl_mean/upl_peak are final: every stamp cell (rng_c |\n'
            'lone_c) within `radius` km [PROPOSED 10] of a non-stamp, non-water upl_type != 0 cell inherits that\n'
            'neighbour\'s base-rise = max(ceiling - z_rec, 0) (EDT nearest + a `smooth` km [PROPOSED 5] gaussian\n'
            'blur), added to its zs and (R22-cap-clipped; see the docstring / build report for the exact reading)\n'
            'its ceiling and lone_target; where the risen zs would land within `margin` m [PROPOSED 100] of its own\n'
            'cap the applied rise compresses so the margin is kept (a safe no-regression floor, never lowers a\n'
            'cell). Per stamp component: cells risen, median/max rise, cap-bind and margin-compressed counts; a\n'
            'stamp with no upland neighbour in reach is left untouched and counted. Flag off = v23 bit-for-bit.\n'
            '\n'
            'l3_uplift_field_v23.py --')

HELPERS = '''def parse_stamp_base_rise_set(spec):
    """v24 (R129/D47, builder_D47FIX): --stamp-base-rise [SET]: 'radius=10;smooth=5;margin=100' over
    SBR_RADIUS_KM, SBR_SMOOTH_KM, SBR_MARGIN_M (all [PROPOSED]; see the build report for the reasoning)."""
    cfg = dict(radius_km=10.0, smooth_km=5.0, margin_m=100.0)
    KEY = {"radius": "radius_km", "smooth": "smooth_km", "margin": "margin_m"}
    for item in [s_.strip() for s_ in (spec or "").split(";") if s_.strip()]:
        k_, eq_, v_ = item.partition("=")
        k_ = k_.strip(); v_ = v_.strip()
        try:
            if not eq_:
                raise ValueError("no '='")
            if k_ not in KEY:
                raise ValueError("unknown key")
            cfg[KEY[k_]] = float(v_)
        except ValueError as e_:
            raise SystemExit(f"REFUSED v24: --stamp-base-rise item {item!r}: {e_} (keys radius, smooth, margin)")
    if cfg["radius_km"] <= 0.0 or cfg["smooth_km"] < 0.0 or cfg["margin_m"] < 0.0:
        raise SystemExit(f"REFUSED v24: radius > 0 km, smooth >= 0 km, margin >= 0 m (got {cfg})")
    return cfg


'''

REPL = [
    # 0. INFRASTRUCTURE, not terrain logic: adopt this codebase's OWN existing CEAROI_PROJECT override convention
    # (already used by l3_seam_grade_v6.py itself, l3_glacial_v7.py, c1_fjord_regions_v4/v5.py,
    # l3_mountain_interiors_v10/v11.py, c1_terrain_routing_qa_v4.py, ...) so a copy of this producer can run from a
    # scratch workspace path (needed for this builder's own smoke tests -- v23 lacked it, unlike its sibling
    # producers). A no-op in production: CEAROI_PROJECT unset => Path(__file__).resolve().parents[3], bit-identical
    # to v23. Not one of the two terrain-behaviour flags; included only so the null proof can be run at all.
    ('import argparse\nimport hashlib\nimport json\n',
     'import argparse\nimport hashlib\nimport json\nimport os\n'),
    ('PROJECT = Path(__file__).resolve().parents[3]\n',
     'PROJECT = Path(os.environ["CEAROI_PROJECT"]) if os.environ.get("CEAROI_PROJECT") else Path(__file__).resolve().parents[3]   # v24: CEAROI_PROJECT override (this codebase\'s own convention; see make_uplift_field_v24.py)\n'),

    # 1. the new CLI flag, before parse_args
    ('    ap.add_argument("--family-blend-km", type=float, default=0.0, help="v23 (D40/F107): gaussian-blend (km) the per-cell acc_crit_km2/d_mult/k_mult/z_start fields across family boundaries, off every drawn stamp/protect cell and every designed upland (asserted bit-exact there); 0 = off, v22 bit-exact")\n'
     '    a = ap.parse_args()\n',
     '    ap.add_argument("--family-blend-km", type=float, default=0.0, help="v23 (D40/F107): gaussian-blend (km) the per-cell acc_crit_km2/d_mult/k_mult/z_start fields across family boundaries, off every drawn stamp/protect cell and every designed upland (asserted bit-exact there); 0 = off, v22 bit-exact")\n'
     '    ap.add_argument("--stamp-base-rise", nargs="?", const="", default=None, help="v24 (R129/D47, builder_D47FIX): every stamp cell (rng_c|lone_c) within radius km of a non-stamp non-water upl_type!=0 cell inherits that neighbour\'s base-rise (EDT nearest + gaussian smooth), added to zs/ceiling/lone_target, R22-cap-clipped with a margin-compression safety clause; optional SET \'radius=10;smooth=5;margin=100\' (off = v23 bit-exact)")\n'
     '    a = ap.parse_args()\n'),

    # 2. the helper function, immediately before def main()
    ('    return by.astype(np.float32), bx.astype(np.float32)\n\n\ndef main():\n',
     '    return by.astype(np.float32), bx.astype(np.float32)\n\n\n' + HELPERS + 'def main():\n'),

    # 3. the new pass itself: right after the v23 family-blend block, before `del dwat` / `out.mkdir(parents=True)`
    ('        print("v23 family-blend (D40/F107):", {k_: v_ for k_, v_ in fb_rep.items()}, flush=True)\n'
     '        del fb_before\n'
     '    del dwat\n'
     '    out.mkdir(parents=True)\n',
     '        print("v23 family-blend (D40/F107):", {k_: v_ for k_, v_ in fb_rep.items()}, flush=True)\n'
     '        del fb_before\n'
     '    sbr_rep = None\n'
     '    if a.stamp_base_rise is not None:   # v24 (R129/D47, builder_D47FIX): off = v23 bit-exact (this whole block never runs)\n'
     '        sbr_cfg = parse_stamp_base_rise_set(a.stamp_base_rise)\n'
     '        sbr_stamp = rng_c | lone_c\n'
     '        sbr_upland_src = (upl_type != 0) & (~sbr_stamp) & (~water_)\n'
     '        if not sbr_stamp.any():\n'
     '            sbr_rep = dict(enabled=True, config=sbr_cfg, note="no range/lone stamp cells on this sheet", components=[])\n'
     '        elif not sbr_upland_src.any():\n'
     '            sbr_rep = dict(enabled=True, config=sbr_cfg, components=[], stamp_px=int(sbr_stamp.sum()),\n'
     '                           touched_px=0, untouched_px=int(sbr_stamp.sum()),\n'
     '                           note="no upl_type!=0 cell on this sheet (no --fjord-regions/--lone-uplands/--island-uplands/--regions/--island-contract upland was built on it) -- every stamp left bit-exact")\n'
     '        else:\n'
     '            sbr_dist_km, (sbr_jy, sbr_jx) = ndimage.distance_transform_edt(~sbr_upland_src, sampling=(dy, dx), return_indices=True)\n'
     '            sbr_rise_src = np.zeros((H, W), np.float64)\n'
     '            sbr_rise_src[sbr_upland_src] = np.maximum(ceiling[sbr_upland_src].astype(np.float64) - z_rec[sbr_upland_src].astype(np.float64), 0.0)\n'
     '            sbr_rise_nn = sbr_rise_src[sbr_jy, sbr_jx]\n'
     '            sbr_s = 0.5 * (dy + dx)\n'
     '            sbr_sigma_px = sbr_cfg["smooth_km"] / max(sbr_s, 1e-6)\n'
     '            sbr_rise_smooth = ndimage.gaussian_filter(sbr_rise_nn, sbr_sigma_px)\n'
     '            sbr_near = sbr_stamp & (sbr_dist_km <= sbr_cfg["radius_km"])\n'
     '            sbr_far = sbr_stamp & ~sbr_near\n'
     '            sbr_rise_nom = np.where(sbr_near, np.maximum(sbr_rise_smooth, 0.0), 0.0)\n'
     '            sbr_cap0 = ceiling.astype(np.float64)   # [PROPOSED] "the existing R22 absolute envelope cap" = this producer\\\'s own ceiling, snapshotted here (see the module docstring)\n'
     '            sbr_zs_old = zs.astype(np.float64)\n'
     '            sbr_ceil_old = ceiling.astype(np.float64)\n'
     '            sbr_margin = sbr_cfg["margin_m"]\n'
     '            sbr_allowed = np.clip(sbr_cap0 - sbr_margin - sbr_zs_old, 0.0, None)\n'
     '            sbr_applied = np.minimum(sbr_rise_nom, sbr_allowed)\n'
     '            sbr_zs_new = sbr_zs_old + sbr_applied\n'
     '            sbr_ceil_new = np.minimum(sbr_ceil_old + sbr_rise_nom, sbr_cap0)\n'
     '            sbr_compressed = sbr_near & (sbr_rise_nom > 1e-6) & (sbr_applied < sbr_rise_nom - 1e-6)\n'
     '            sbr_cap_bind = sbr_near & (sbr_rise_nom > 1e-6)\n'
     '            zs = np.where(sbr_stamp, sbr_zs_new, zs).astype(np.float32)\n'
     '            ceiling = np.where(sbr_stamp, sbr_ceil_new, ceiling).astype(np.float32)\n'
     '            lone_target = np.where(lone_c, ceiling, lone_target).astype(np.float32)\n'
     '            sbr_lab, sbr_n = ndimage.label(sbr_stamp, np.ones((3, 3), bool))\n'
     '            sbr_ids = np.arange(1, sbr_n + 1)\n'
     '            sbr_risen_mask = sbr_applied > 1e-6\n'
     '            sbr_size_c = ndimage.sum(np.ones((H, W), np.uint8), sbr_lab, sbr_ids) if sbr_n else np.array([])\n'
     '            sbr_far_c = ndimage.sum(sbr_far, sbr_lab, sbr_ids) if sbr_n else np.array([])\n'
     '            sbr_risen_c = ndimage.sum(sbr_risen_mask, sbr_lab, sbr_ids) if sbr_n else np.array([])\n'
     '            sbr_capbind_c = ndimage.sum(sbr_cap_bind, sbr_lab, sbr_ids) if sbr_n else np.array([])\n'
     '            sbr_compressed_c = ndimage.sum(sbr_compressed, sbr_lab, sbr_ids) if sbr_n else np.array([])\n'
     '            sbr_lab_r = sbr_lab[sbr_risen_mask]; sbr_val_r = sbr_applied[sbr_risen_mask]\n'
     '            sbr_order = np.argsort(sbr_lab_r, kind="stable")\n'
     '            sbr_lab_rs = sbr_lab_r[sbr_order]; sbr_val_rs = sbr_val_r[sbr_order]\n'
     '            sbr_lo = np.searchsorted(sbr_lab_rs, sbr_ids); sbr_hi = np.searchsorted(sbr_lab_rs, sbr_ids, side="right")\n'
     '            sbr_components = []\n'
     '            for sbr_i, sbr_cid in enumerate(sbr_ids):\n'
     '                sbr_vals = sbr_val_rs[sbr_lo[sbr_i]:sbr_hi[sbr_i]]\n'
     '                sbr_cy, sbr_cx = ndimage.center_of_mass(sbr_lab == sbr_cid)\n'
     '                sbr_components.append(dict(comp_id=int(sbr_cid), size_px=int(sbr_size_c[sbr_i]),\n'
     '                    near_upland_px=int(sbr_size_c[sbr_i] - sbr_far_c[sbr_i]), far_no_neighbor_px=int(sbr_far_c[sbr_i]),\n'
     '                    risen_px=int(sbr_risen_c[sbr_i]), median_rise_m=round(float(np.median(sbr_vals)), 2) if sbr_vals.size else 0.0,\n'
     '                    max_rise_m=round(float(np.max(sbr_vals)), 2) if sbr_vals.size else 0.0,\n'
     '                    cap_bind_px=int(sbr_capbind_c[sbr_i]), margin_compressed_px=int(sbr_compressed_c[sbr_i]),\n'
     '                    centroid_yx=[round(float(sbr_cy), 1), round(float(sbr_cx), 1)]))\n'
     '            sbr_n_touched = int((sbr_risen_c > 0).sum()); sbr_n_untouched = int(sbr_n - sbr_n_touched)\n'
     '            sbr_rep = dict(enabled=True, config=sbr_cfg, stamp_components=int(sbr_n), stamp_px=int(sbr_stamp.sum()),\n'
     '                           near_upland_px=int(sbr_near.sum()), far_no_neighbor_px=int(sbr_far.sum()),\n'
     '                           components_touched=sbr_n_touched, components_untouched_no_neighbor=sbr_n_untouched,\n'
     '                           risen_px_total=int(sbr_risen_mask.sum()), cap_bind_px_total=int(sbr_cap_bind.sum()),\n'
     '                           margin_compressed_px_total=int(sbr_compressed.sum()),\n'
     '                           median_rise_m_overall=round(float(np.median(sbr_applied[sbr_risen_mask])), 2) if sbr_risen_mask.any() else 0.0,\n'
     '                           max_rise_m_overall=round(float(np.max(sbr_applied)), 2) if sbr_applied.size else 0.0,\n'
     '                           cap_reading="[PROPOSED] cap = this producer\\\'s own ceiling value at the stamp cell, snapshotted immediately before this pass "\n'
     '                                       "(the R22-tier-respecting value lines ~511-529 already assigned); ceiling therefore never rises past its pre-fix "\n'
     '                                       "value here when rise > 0 -- only zs (the start/base) rises, kept >= margin_m below the cap. See the build report "\n'
     '                                       "for the alternative (headroom-granting) reading this does NOT implement.",\n'
     '                           components=sbr_components)\n'
     '            del sbr_dist_km, sbr_jy, sbr_jx, sbr_rise_src, sbr_rise_nn, sbr_rise_smooth, sbr_near, sbr_far, sbr_rise_nom\n'
     '            del sbr_cap0, sbr_zs_old, sbr_ceil_old, sbr_allowed, sbr_applied, sbr_zs_new, sbr_ceil_new, sbr_compressed, sbr_cap_bind\n'
     '            del sbr_lab, sbr_risen_mask, sbr_size_c, sbr_far_c, sbr_risen_c, sbr_capbind_c, sbr_compressed_c, sbr_lab_r, sbr_val_r, sbr_order, sbr_lab_rs, sbr_val_rs, sbr_lo, sbr_hi\n'
     '        print("v24 stamp-base-rise (D47/R129):", {k_: v_ for k_, v_ in sbr_rep.items() if k_ != "components"}, flush=True)\n'
     '    del dwat\n'
     '    out.mkdir(parents=True)\n'),

    # 4. record the v24 report in the uplift_table.json
    ('    rep["family_blend_v23"] = fb_rep\n'
     '    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n',
     '    rep["family_blend_v23"] = fb_rep\n'
     '    rep["stamp_base_rise_v24"] = sbr_rep\n'
     '    (out / f"{slug}_uplift_table.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")\n'),
]


def build(text):
    for old, new in REPL:
        n = text.count(old)
        assert n == 1, f"anchor occurs {n} times: {old[:120]!r}"
        text = text.replace(old, new, 1)
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 40, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    assert text.count("def parse_stamp_base_rise_set(") == 1
    assert text.count("sbr_rep = None") == 1
    assert text.count('rep["stamp_base_rise_v24"] = sbr_rep') == 1
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true", help="rebuild and compare with the existing --out; write nothing")
    a = ap.parse_args()
    src = Path(a.src); out = Path(a.out)
    assert src.exists(), src
    raw = src.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    text = src.read_text(encoding="utf-8")
    assert text.startswith('#!/usr/bin/env python3\n"""\nl3_uplift_field_v23.py --'), f"unexpected source head: {text[:60]!r}"
    out_text = build(text)
    compile(out_text, str(out), "exec")
    if a.check:
        same = out.exists() and out.read_text(encoding="utf-8") == out_text
        print("identical" if same else "DIFFERS", out)
        print("src sha256", hashlib.sha256(raw).hexdigest(), src.name)
        if out.exists():
            print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest(), out.name)
        raise SystemExit(0 if same else 1)
    if out.exists():
        raise SystemExit(f"REFUSED: {out} exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(out_text, encoding="utf-8", newline=nl)
    print(f"wrote {out} from {src}")
    print("src sha256", hashlib.sha256(raw).hexdigest())
    print("out sha256", hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
