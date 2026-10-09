#!/usr/bin/env python3
r"""make_uplift_field_v25.py -- builder_D47V25 (R135-1/D47 "option 3", AUTHOR_RULINGS_2026-10-05_R135.md;
plan CEAROI_S13_FINAL_TERRAIN_PLAN_2026-10-03.md r2 Sec 4.1f): l3_uplift_field_v24 -> v25, the SAME flag
(--stamp-base-rise), its CAP SEMANTICS CHANGED per the author's "option 3" ruling. No new flag; no new CLI
surface. The null path is unchanged: flag off = v24 bit-for-bit = v23 bit-for-bit.

v24's reading (REJECTED by R135-1 p3, "do not squash ranges"): the cap was the stamp's OWN pre-fix ceiling
value (R22-tier / range-type / island-contract derived), snapshotted before the pass. Under that reading,
min(ceiling_old + rise, cap_old) == cap_old always (cap_old IS ceiling_old): the ceiling never moved, only
zs (the base) rose toward the frozen ceiling -- compressing the relief the higher the base climbed.

v25's reading (R135-1, the author verbatim, "d47, option 3 ... the only authored limit is the one imposed
by gravity and then relaxed by 1.10 by illiriac rock strength ... if the fix would raise a mountain
500m-2000m as long as that doesn't exceed planetary limits then accept the raising of the range. do not
squash ranges"):
  - THE ONLY CAP IS HARD_CAP_M = 8,424.0 m (the gravity relief ceiling x1.10 illiriac; canon "max sustainable
    peak", CEAROI_V3_CONSTANTS.md "Relief ceiling (v3)", author-locked 2026-09-16). R22 tiers / range-type
    ceilings / the island contract are NOT reintroduced as caps here (R135-1 p2: they were the GENERAL
    design heights picked at design time, not caps for this fix).
  - ceiling_new = min(ceiling_old + rise, HARD_CAP_M) -- the summit target rises WITH the rise (not frozen).
  - lone_target is re-derived from the (now risen) ceiling at every lone_c cell, exactly as v24 already did
    (lone_target tracks ceiling exactly there; no other per-stamp summit/target field exists for range cells
    -- the driver (l3_mountain_lem) reads only `ceiling` and `lone_target` from this producer's npz for
    rng_c/lone_c cells; checked against the installed driver v41, which loads exactly F["ceiling"] and
    F["lone_target"] and nothing else per-stamp).
  - zs (the base) rises by the SAME delta that was actually applied to the ceiling (post hard-cap-clip), not
    by the raw nominal rise. This is the mechanism that satisfies "do not squash ranges": the gap
    (ceiling - zs) -- the relief/prominence the R100-5 rule protects -- is IDENTICAL before and after this
    pass, in every case, including when the hard cap binds (the range then simply rises by less than the
    nominal amount, rather than being squashed). [PROPOSED, stated explicitly per R15-8: a reading that
    instead gave zs the raw uncapped nominal rise while clamping only the ceiling would let a base catch up
    on its own summit when the hard cap binds -- exactly the squashing R135-1 forbids. This reading is the
    conservative one that can never squash and never produces zs > ceiling.]
  - A defensive non-regression guard: if a stamp cell's pre-fix ceiling is already >= HARD_CAP_M (should not
    occur under the current producers, but checked instead of assumed), its ceiling is left exactly as is
    (never lowered to meet the hard cap) and that cell counts toward cap_bind with zero rise applied.
  - `margin` (SET key, unchanged) no longer compresses anything -- v24's "stay margin_m below cap_old"
    mechanism was itself a cap-adjacent compression device, the kind R135-1 retires. [PROPOSED reading] it is
    repurposed as a pure reporting threshold: cells risen to within `margin` m of HARD_CAP_M without actually
    binding it are counted as near_cap_px (informational only, not a gate, not a second cap).
  - Per-component report (same per-stamp-component granularity as v24) now also carries: cap_bind_px /
    cap_bind components (R135-1 p4: "if we hit unnatural limits present and explain" -- expected ~0 on every
    sheet the author has described so far), the forgone metres where it binds, and the R135-1(4)
    habitability note -- land area NEWLY pushed (by this pass) above [PROPOSED] 2,500 m / 3,000 m (the R112
    ice-line band), per component (with a >30%-of-component-area flag) and by 5-degree latitude band
    sheet-wide. These habitability figures are measured on this STAGE's TARGET field (ceiling), not the
    driver's final carved surface -- flagged as such in the report.

Null proof: flag omitted -> this whole block is skipped exactly as in v24/v23 (the conditional
`if a.stamp_base_rise is not None:` is untouched) -- bit-for-bit. Every REPL/marker anchor is asserted to
occur exactly once in build().

    python make_uplift_field_v25.py --src <installed l3_uplift_field_v24.py> --out l3_uplift_field_v25.py [--check]
"""
import argparse
import hashlib
from pathlib import Path

HEAD_OLD = '"""\nl3_uplift_field_v24.py --'
HEAD_NEW = ('"""\n'
            'l3_uplift_field_v25.py -- v24 with the SAME --stamp-base-rise flag, its CAP SEMANTICS CHANGED\n'
            '(builder_D47V25, R135-1/D47 "option 3", AUTHOR_RULINGS_2026-10-05_R135.md; plan r2 Sec 4.1f): the\n'
            'only cap is the planetary limit HARD_CAP_M = 8,424.0 m (gravity relief ceiling x1.10 illiriac,\n'
            "CEAROI_V3_CONSTANTS.md 'Relief ceiling (v3)'); ceiling_new = min(ceiling_old + rise, 8424.0) --\n"
            'the summit rises WITH the base (v24 froze the ceiling at its pre-fix value and only let the base\n'
            'rise, compressing the relief -- REJECTED, "do not squash ranges"); lone_target re-derived from the\n'
            'risen ceiling exactly as v24 did; zs rises by the SAME delta actually applied to the ceiling (post\n'
            'hard-cap-clip), so relief/prominence (R100-5) is kept exactly even where the hard cap binds. R22\n'
            'tiers / range-type ceilings / the island contract are NOT reintroduced as caps. `margin` (same SET\n'
            'key) no longer compresses anything -- [PROPOSED] repurposed as a near-cap reporting threshold only.\n'
            'Per-component report adds cap_bind (expected ~0; reported exactly when it binds, with the forgone\n'
            'metres) and the R135-1(4) habitability note (area newly pushed above [PROPOSED] 2,500 m / 3,000 m,\n'
            'the R112 ice-line band, per component with a >30%-of-area flag, and by 5-degree latitude band).\n'
            'Flag off = v24 bit-for-bit = v23 bit-for-bit.\n'
            '\n'
            'l3_uplift_field_v24.py --')

# ---- simple single-occurrence text swaps (CLI help / messages / report key) ----
REPL_SIMPLE = [
    ('    ap.add_argument("--stamp-base-rise", nargs="?", const="", default=None, help="v24 (R129/D47, builder_D47FIX): every stamp cell (rng_c|lone_c) within radius km of a non-stamp non-water upl_type!=0 cell inherits that neighbour\'s base-rise (EDT nearest + gaussian smooth), added to zs/ceiling/lone_target, R22-cap-clipped with a margin-compression safety clause; optional SET \'radius=10;smooth=5;margin=100\' (off = v23 bit-exact)")\n',
     '    ap.add_argument("--stamp-base-rise", nargs="?", const="", default=None, help="v25 (R135-1/D47 \'option 3\', builder_D47V25): every stamp cell (rng_c|lone_c) within radius km of a non-stamp non-water upl_type!=0 cell inherits that neighbour\'s base-rise (EDT nearest + gaussian smooth), added to zs AND ceiling/lone_target by the SAME applied delta (relief/prominence kept exactly); the ONLY cap is the planetary limit 8,424 m -- R22/range-type/island-contract caps NOT reintroduced; optional SET \'radius=10;smooth=5;margin=100\' (margin now a near-cap reporting threshold only; off = v24 = v23 bit-exact)")\n'),

    ('def parse_stamp_base_rise_set(spec):\n'
     '    """v24 (R129/D47, builder_D47FIX): --stamp-base-rise [SET]: \'radius=10;smooth=5;margin=100\' over\n'
     '    SBR_RADIUS_KM, SBR_SMOOTH_KM, SBR_MARGIN_M (all [PROPOSED]; see the build report for the reasoning)."""\n',
     'def parse_stamp_base_rise_set(spec):\n'
     '    """v25 (R135-1/D47 \'option 3\', builder_D47V25): --stamp-base-rise [SET]: \'radius=10;smooth=5;margin=100\'\n'
     '    over SBR_RADIUS_KM, SBR_SMOOTH_KM, SBR_MARGIN_M (unchanged keys from v24; all [PROPOSED]; margin is now a\n'
     '    near-cap reporting threshold only -- see the build report / module docstring for the reasoning)."""\n'),

    ('            raise SystemExit(f"REFUSED v24: --stamp-base-rise item {item!r}: {e_} (keys radius, smooth, margin)")\n',
     '            raise SystemExit(f"REFUSED v25: --stamp-base-rise item {item!r}: {e_} (keys radius, smooth, margin)")\n'),

    ('    if cfg["radius_km"] <= 0.0 or cfg["smooth_km"] < 0.0 or cfg["margin_m"] < 0.0:\n'
     '        raise SystemExit(f"REFUSED v24: radius > 0 km, smooth >= 0 km, margin >= 0 m (got {cfg})")\n',
     '    if cfg["radius_km"] <= 0.0 or cfg["smooth_km"] < 0.0 or cfg["margin_m"] < 0.0:\n'
     '        raise SystemExit(f"REFUSED v25: radius > 0 km, smooth >= 0 km, margin >= 0 m (got {cfg})")\n'),

    ('        print("v24 stamp-base-rise (D47/R129):", {k_: v_ for k_, v_ in sbr_rep.items() if k_ != "components"}, flush=True)\n',
     '        print("v25 stamp-base-rise (D47/R135-1):", {k_: v_ for k_, v_ in sbr_rep.items() if k_ != "components"}, flush=True)\n'),

    ('    rep["stamp_base_rise_v24"] = sbr_rep\n',
     '    rep["stamp_base_rise_v25"] = sbr_rep\n'),
]

# ---- the core computation block: replaced wholesale between two unique, unescaped markers ----
CORE_START_MARKER = '            sbr_cap0 = ceiling.astype(np.float64)'
CORE_END_MARKER = ('            del sbr_lab, sbr_risen_mask, sbr_size_c, sbr_far_c, sbr_risen_c, sbr_capbind_c, '
                    'sbr_compressed_c, sbr_lab_r, sbr_val_r, sbr_order, sbr_lab_rs, sbr_val_rs, sbr_lo, sbr_hi\n')

NEW_CORE = '''            HARD_CAP_M = 8424.0   # R135-1 ("option 3"): the ONLY cap -- the planetary limit (gravity relief ceiling x1.10 illiriac; CEAROI_V3_CONSTANTS.md "Relief ceiling (v3)", author-locked 2026-09-16). R22 tiers / range-type ceilings / the island contract are NOT reintroduced as caps (R135-1 p2).
            sbr_zs_old = zs.astype(np.float64)
            sbr_ceil_old = ceiling.astype(np.float64)
            sbr_ceil_new = np.where(sbr_ceil_old >= HARD_CAP_M, sbr_ceil_old, np.minimum(sbr_ceil_old + sbr_rise_nom, HARD_CAP_M))   # never lowers a cell already at/above the hard cap
            sbr_applied = sbr_ceil_new - sbr_ceil_old   # R135-1 p3: the SAME delta (post hard-cap-clip) raises the base AND the summit -- relief/prominence (R100-5) is never squashed by this pass; only the planetary limit can reduce the realized rise below nominal
            sbr_zs_new = np.minimum(sbr_zs_old + sbr_applied, HARD_CAP_M)   # safety clip only -- zs_old <= ceiling_old already (pre-existing invariant) makes this a no-op in practice
            sbr_margin = sbr_cfg["margin_m"]
            sbr_cap_bind = sbr_near & (sbr_rise_nom > 1e-6) & (sbr_applied < sbr_rise_nom - 1e-6)   # R135-1 p4: the planetary limit actually binding (expected rare; reported exactly, not silently absorbed)
            sbr_forgone = np.where(sbr_cap_bind, sbr_rise_nom - sbr_applied, 0.0)   # metres of nominal rise NOT realized because 8,424 m bound
            sbr_near_cap = sbr_near & (sbr_rise_nom > 1e-6) & ((HARD_CAP_M - sbr_ceil_new) <= sbr_margin) & ~sbr_cap_bind   # [PROPOSED] reading of "margin" under R135-1: v24's margin-COMPRESSION mechanism is retired (no second, lower cap); margin now only flags cells risen to within margin_m of 8,424 m (informational, not a gate)
            zs = np.where(sbr_stamp, sbr_zs_new, zs).astype(np.float32)
            ceiling = np.where(sbr_stamp, sbr_ceil_new, ceiling).astype(np.float32)
            lone_target = np.where(lone_c, ceiling, lone_target).astype(np.float32)
            sbr_risen_mask = sbr_applied > 1e-6
            sbr_above25_before = sbr_ceil_old >= 2500.0; sbr_above25_after = sbr_ceil_new >= 2500.0   # R135-1(4)/R112 habitability note: [PROPOSED] 2,500 m / 3,000 m ice-line reading, measured on this stage's TARGET field (ceiling) -- the driver's final carved surface may differ
            sbr_above30_before = sbr_ceil_old >= 3000.0; sbr_above30_after = sbr_ceil_new >= 3000.0
            sbr_newly25 = sbr_risen_mask & sbr_above25_after & ~sbr_above25_before
            sbr_newly30 = sbr_risen_mask & sbr_above30_after & ~sbr_above30_before
            sbr_lab, sbr_n = ndimage.label(sbr_stamp, np.ones((3, 3), bool))
            sbr_ids = np.arange(1, sbr_n + 1)
            sbr_size_c = ndimage.sum(np.ones((H, W), np.uint8), sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_far_c = ndimage.sum(sbr_far, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_risen_c = ndimage.sum(sbr_risen_mask, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_capbind_c = ndimage.sum(sbr_cap_bind, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_nearcap_c = ndimage.sum(sbr_near_cap, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_newly25_c = ndimage.sum(sbr_newly25, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_newly30_c = ndimage.sum(sbr_newly30, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_total30after_c = ndimage.sum(sbr_above30_after, sbr_lab, sbr_ids) if sbr_n else np.array([])
            sbr_lab_r = sbr_lab[sbr_risen_mask]; sbr_val_r = sbr_applied[sbr_risen_mask]
            sbr_order = np.argsort(sbr_lab_r, kind="stable")
            sbr_lab_rs = sbr_lab_r[sbr_order]; sbr_val_rs = sbr_val_r[sbr_order]
            sbr_lo = np.searchsorted(sbr_lab_rs, sbr_ids); sbr_hi = np.searchsorted(sbr_lab_rs, sbr_ids, side="right")
            sbr_yy, sbr_xx = np.nonzero(sbr_stamp)
            sbr_lat_vals, _ = SG.sheet_geom(slug).latlon(sbr_yy.astype(np.float64), sbr_xx.astype(np.float64))
            sbr_lat = np.full((H, W), np.nan, np.float64); sbr_lat[sbr_yy, sbr_xx] = sbr_lat_vals
            sbr_components = []
            for sbr_i, sbr_cid in enumerate(sbr_ids):
                sbr_vals = sbr_val_rs[sbr_lo[sbr_i]:sbr_hi[sbr_i]]
                sbr_cy, sbr_cx = ndimage.center_of_mass(sbr_lab == sbr_cid)
                sbr_cmask = sbr_lab == sbr_cid
                sbr_csize = float(sbr_size_c[sbr_i]) if sbr_size_c.size else 0.0
                sbr_lat_c = sbr_lat[sbr_cmask]; sbr_lat_c = sbr_lat_c[np.isfinite(sbr_lat_c)]
                sbr_components.append(dict(comp_id=int(sbr_cid), size_px=int(sbr_size_c[sbr_i]),
                    near_upland_px=int(sbr_size_c[sbr_i] - sbr_far_c[sbr_i]), far_no_neighbor_px=int(sbr_far_c[sbr_i]),
                    risen_px=int(sbr_risen_c[sbr_i]), median_rise_m=round(float(np.median(sbr_vals)), 2) if sbr_vals.size else 0.0,
                    max_rise_m=round(float(np.max(sbr_vals)), 2) if sbr_vals.size else 0.0,
                    cap_bind_px=int(sbr_capbind_c[sbr_i]), near_cap_px=int(sbr_nearcap_c[sbr_i]),
                    newly_above_2500m_px=int(sbr_newly25_c[sbr_i]), newly_above_2500m_share=round(float(sbr_newly25_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    newly_above_3000m_px=int(sbr_newly30_c[sbr_i]), newly_above_3000m_share=round(float(sbr_newly30_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    total_above_3000m_after_share=round(float(sbr_total30after_c[sbr_i]) / sbr_csize, 4) if sbr_csize else 0.0,
                    ice_line_flag=bool(sbr_csize and (float(sbr_newly30_c[sbr_i]) / sbr_csize) > 0.30),
                    lat_deg_mean=round(float(np.mean(sbr_lat_c)), 3) if sbr_lat_c.size else None,
                    lat_deg_min_max=[round(float(sbr_lat_c.min()), 3), round(float(sbr_lat_c.max()), 3)] if sbr_lat_c.size else None,
                    centroid_yx=[round(float(sbr_cy), 1), round(float(sbr_cx), 1)]))
            sbr_n_touched = int((sbr_risen_c > 0).sum()); sbr_n_untouched = int(sbr_n - sbr_n_touched)
            sbr_band_rep = []
            if sbr_risen_mask.any():
                sbr_lat_r = sbr_lat[sbr_risen_mask]; sbr_fin = np.isfinite(sbr_lat_r)
                if sbr_fin.any():
                    sbr_band_id = np.floor(sbr_lat_r[sbr_fin] / 5.0).astype(np.int64)
                    sbr_n25_r = sbr_newly25[sbr_risen_mask][sbr_fin]; sbr_n30_r = sbr_newly30[sbr_risen_mask][sbr_fin]
                    for sbr_b in sorted(set(sbr_band_id.tolist())):
                        sbr_bm = sbr_band_id == sbr_b
                        sbr_band_rep.append(dict(lat_band_deg=[int(sbr_b * 5), int(sbr_b * 5 + 5)], risen_px=int(sbr_bm.sum()),
                                                  newly_above_2500m_px=int(sbr_n25_r[sbr_bm].sum()),
                                                  newly_above_3000m_px=int(sbr_n30_r[sbr_bm].sum())))
            sbr_rep = dict(enabled=True, config=sbr_cfg, stamp_components=int(sbr_n), stamp_px=int(sbr_stamp.sum()),
                           near_upland_px=int(sbr_near.sum()), far_no_neighbor_px=int(sbr_far.sum()),
                           components_touched=sbr_n_touched, components_untouched_no_neighbor=sbr_n_untouched,
                           risen_px_total=int(sbr_risen_mask.sum()),
                           cap_bind_px_total=int(sbr_cap_bind.sum()),
                           cap_bind_components_total=int((sbr_capbind_c > 0).sum()) if sbr_n else 0,
                           cap_bind_forgone_m_median=round(float(np.median(sbr_forgone[sbr_cap_bind])), 2) if sbr_cap_bind.any() else 0.0,
                           cap_bind_forgone_m_max=round(float(np.max(sbr_forgone)), 2) if sbr_forgone.size else 0.0,
                           near_cap_px_total=int(sbr_near_cap.sum()),
                           median_rise_m_overall=round(float(np.median(sbr_applied[sbr_risen_mask])), 2) if sbr_risen_mask.any() else 0.0,
                           max_rise_m_overall=round(float(np.max(sbr_applied[sbr_risen_mask])), 2) if sbr_risen_mask.any() else 0.0,   # masked by sbr_risen_mask: sbr_applied is NaN at the ~58M non-stamp cells where the pre-existing ceiling sentinel is +inf (inf - inf), harmless there (never written to zs/ceiling/lone_target, which are all np.where(sbr_stamp, ...)-gated) but unmasked np.max would propagate the NaN into this one report field
                           newly_above_2500m_px_total=int(sbr_newly25.sum()), newly_above_3000m_px_total=int(sbr_newly30.sum()),
                           mean_px_area_km2=round(float(dy * dx), 4),
                           habitability_by_lat_band=sbr_band_rep,
                           cap_reading="R135-1 (\\'option 3\\', 2026-10-05): the ONLY cap is the planetary limit HARD_CAP_M = 8,424.0 m (gravity relief ceiling "
                                       "x1.10 illiriac; CEAROI_V3_CONSTANTS.md \\'Relief ceiling (v3)\\', author-locked 2026-09-16); ceiling_new = min(ceiling_old "
                                       "+ rise, 8424.0); lone_target is re-derived from the updated ceiling (tracks it exactly at every lone_c cell, as v24 "
                                       "already relied on); the SAME applied delta (post hard-cap-clip) raises zs, so relief/prominence (R100-5) is kept "
                                       "exactly even where the hard cap binds -- only the hard cap itself can reduce the realized rise below nominal "
                                       "(reported as cap_bind, expected near-zero on this sheet). R22 tiers / range-type ceilings / the island contract "
                                       "are NOT reintroduced as caps (R135-1 p2). [PROPOSED] \\'margin\\' no longer compresses anything -- v24\\'s margin-below-"
                                       "the-old-cap compression is exactly the kind of extra cap R135-1 rejects; margin now only flags near_cap_px "
                                       "(risen within margin_m of 8,424 m without yet binding it), informational, not a gate. Habitability figures are "
                                       "measured on this stage\\'s TARGET field (ceiling), not the driver\\'s final carved surface; see the driver\\'s own "
                                       "report for realized elevations.",
                           components=sbr_components)
            del sbr_dist_km, sbr_jy, sbr_jx, sbr_rise_src, sbr_rise_nn, sbr_rise_smooth, sbr_near, sbr_far, sbr_rise_nom
            del sbr_zs_old, sbr_ceil_old, sbr_ceil_new, sbr_applied, sbr_zs_new, sbr_margin, sbr_cap_bind, sbr_forgone, sbr_near_cap
            del sbr_risen_mask, sbr_above25_before, sbr_above25_after, sbr_above30_before, sbr_above30_after, sbr_newly25, sbr_newly30
            del sbr_lab, sbr_size_c, sbr_far_c, sbr_risen_c, sbr_capbind_c, sbr_nearcap_c, sbr_newly25_c, sbr_newly30_c, sbr_total30after_c
            del sbr_lab_r, sbr_val_r, sbr_order, sbr_lab_rs, sbr_val_rs, sbr_lo, sbr_hi, sbr_yy, sbr_xx, sbr_lat_vals, sbr_lat, sbr_band_rep
'''


def build(text):
    # 1. head docstring swap
    idx = text.find(HEAD_OLD)
    assert 0 <= idx < 40, "head docstring anchor not at the head"
    text = text[:idx] + HEAD_NEW + text[idx + len(HEAD_OLD):]
    # 2. simple single-occurrence swaps
    for old, new in REPL_SIMPLE:
        n = text.count(old)
        assert n == 1, f"REPL_SIMPLE anchor occurs {n} times: {old[:120]!r}"
        text = text.replace(old, new, 1)
    # 3. the core computation block, located by two unique markers and replaced wholesale
    assert text.count(CORE_START_MARKER) == 1, f"core start marker occurs {text.count(CORE_START_MARKER)} times"
    assert text.count(CORE_END_MARKER) == 1, f"core end marker occurs {text.count(CORE_END_MARKER)} times"
    si = text.find(CORE_START_MARKER)
    ei = text.find(CORE_END_MARKER) + len(CORE_END_MARKER)
    assert si < ei
    text = text[:si] + NEW_CORE + text[ei:]
    # sanity: the old v24-only symbols must be gone, the new v25 symbols must be present exactly once
    for gone in ("sbr_cap0", "sbr_allowed", "sbr_compressed"):
        assert gone not in text, f"v24 symbol {gone!r} should not survive in v25"
    assert text.count("HARD_CAP_M = 8424.0") == 1
    assert text.count("sbr_cap_bind = sbr_near") == 1
    assert text.count('rep["stamp_base_rise_v25"] = sbr_rep') == 1
    assert text.count("def parse_stamp_base_rise_set(") == 1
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
    assert text.startswith('#!/usr/bin/env python3\n"""\nl3_uplift_field_v24.py --'), f"unexpected source head: {text[:60]!r}"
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
