#!/usr/bin/env python3
r"""make_mountain_interiors_v4.py (Builder I4, 2026-10-02) -- patcher: l3_mountain_interiors_v3.py -> v4.

Exact-string replacements (count == 1 asserted each) against the INSTALLED v3
(sha256 b87c45b63761e15236cc481dc727513ce5fd2fae1bd1667656a12a57cf6c22cd), read from
<SCR>\builder_I3\l3_mountain_interiors_v3.py (the builder workspace copy; same bytes as the one the
integrator will install). Writes l3_mountain_interiors_v4.py into THIS workspace only (never into scripts/).
Every new flag defaults OFF / to v3's constant, so v4 with no new flags is byte-for-byte source-identical
in behaviour (proved by --check: AST parse + the producer's own --dry null proof, run separately).

New flags (the six integrator-found defects, R123-4):
  1. --stable-seed
  2. --lake-r12-delta (+ CONTAINMENT: every raised lake's 1-cell shore >= surface + 1 m)
  3. --floor-crest-cap FRAC
  4. --outlet-fill-spill (+ --spill-margin-m)
  5. --outlet-slope-limit DEG
  6. (report-only, no flag) interior.below_floor_share / interior.tapered_share

Run with --check to build + hash + AST-parse.
"""
from __future__ import annotations
import argparse, hashlib, sys
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\4a6a0a52-4611-489e-a654-373dc27d01b9\scratchpad\builder_I3\l3_mountain_interiors_v3.py")
SRC_SHA_EXPECTED = "b87c45b63761e15236cc481dc727513ce5fd2fae1bd1667656a12a57cf6c22cd"
OUT = Path(__file__).resolve().parent / "l3_mountain_interiors_v4.py"


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha_text(t):
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def replace1(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit(f"REFUSED: patch block {label!r} matched {n} times (need exactly 1)")
    return text.replace(old, new, 1)


def build():
    src_sha = sha_file(SRC)
    if src_sha != SRC_SHA_EXPECTED:
        raise SystemExit(f"REFUSED: source sha256 {src_sha} != expected {SRC_SHA_EXPECTED}")
    text = SRC.read_text(encoding="utf-8")

    # ================================================================== header / version
    text = replace1(text,
        'r"""l3_mountain_interiors_v3.py (Builder I3, 2026-10-02) -- v2 + the integrator\'s fix round (audit F103 follow-up).\n',
        'r"""l3_mountain_interiors_v4.py (Builder I4, 2026-10-02) -- v3 + the integrator\'s second fix round (R123-4).\n',
        "header_v4_line1")

    text = replace1(text,
        "THE ORIGINAL v2 DOCSTRING (unchanged, for reference) FOLLOWS:\n",
        "v4 fixes six v3 defects found in review, each behind a new flag (all default OFF => bit-exact to v3):\n"
        "  1. --stable-seed: v2/v3 seeded the pass-plains noise with abs(hash(a.slug)), salted per-process by\n"
        "     PYTHONHASHSEED; this uses a stable sha256 digest of the slug instead, so the pass noise is bit-\n"
        "     identical across repeated runs with no env var needed.\n"
        "  2. --lake-r12-delta: v3's --lake-r12-all re-set a raised lake to (ring mean AFTER) - 35 m, re-deriving\n"
        "     an ABSOLUTE level from the wrong-radius ring; R12 is linear, so the correct re-set keeps the SAME\n"
        "     ring both times: new_surface = old_surface + (ring mean after - ring mean before). Applies where\n"
        "     the ring rose > 10 m; lakes > 10,000 km2 are reported as conflicts, not changed. Also adds\n"
        "     CONTAINMENT: every raised lake's immediate (1-cell) shore is raised to >= surface + 1 m where it\n"
        "     would otherwise be submerged.\n"
        "  3. --floor-crest-cap FRAC: caps the enforced interior floor at FRAC x the local crest field (R117-7\n"
        "     mirror), so a basin's floor target can never exceed the ridges that enclose it.\n"
        "  4. --outlet-fill-spill (+ --spill-margin-m): when a closed basin has no path to the sea or lower\n"
        "     exterior even widened, fills it to its SPILL level (the lowest reachable lake surface or exterior\n"
        "     land, + margin) as a sediment plain, then carves the outlet from that raised floor toward the\n"
        "     water body or land reached.\n"
        "  5. --outlet-slope-limit DEG: inside each outlet corridor (the cells the carve changed, dilated by 3\n"
        "     cells), iteratively LOWERS (never raises) any cell whose slope to a lower neighbour exceeds DEG,\n"
        "     physical units, until none does or 200 iterations pass.\n"
        "  6. A per-cell floor report (not a gate): interior.below_floor_share (cells below 0.97 x the enforced\n"
        "     local floor) and interior.tapered_share (cells where the blend/no-wall taper w x ctaper < 0.9), so\n"
        "     the per-component floor_target_m (an unweighted mean of the untapered target) is no longer read\n"
        "     on its own.\n\n"
        "THE ORIGINAL v2 DOCSTRING (unchanged, for reference) FOLLOWS:\n",
        "header_v4_doc")

    text = replace1(text, 'VERSION = "l3_mountain_interiors_v3"', 'VERSION = "l3_mountain_interiors_v4"', "version")

    # ================================================================== new defaults
    text = replace1(text,
        "D_OUTLET_WIDEN_MAX = 4                                # [v3] --outlet-to-sea: widen the search margin by x2 up to this many times\n"
        "SEED = 20260918\n",
        "D_OUTLET_WIDEN_MAX = 4                                # [v3] --outlet-to-sea: widen the search margin by x2 up to this many times\n"
        "D_LAKE_RING_RISE_MIN = 10.0                           # [v4] --lake-r12-delta: re-set a lake whose ring rose more than this (m)\n"
        "D_FLOOR_CREST_CAP = 0.0                               # [v4] --floor-crest-cap: cap the floor target at this x local crest (0 = off)\n"
        "D_SPILL_MARGIN_M = 5.0                                # [v4] --outlet-fill-spill: fill to the spill level + this margin\n"
        "D_OUTLET_SLOPE_LIMIT_DEG = 0.0                        # [v4] --outlet-slope-limit: lower corridor cells steeper than this (0 = off)\n"
        "SEED = 20260918\n",
        "new_defaults")

    # ================================================================== defect 3: floor-crest-cap
    text = replace1(text,
        "    crest = _coarse_stat(Z, mtn, args.ridge_pct, args.ridge_dilate_km, med_km)\n"
        "    ft_field = floor_target(crest, args.floor_lo, args.floor_hi, args.ridge_lo, args.ridge_hi)\n",
        "    crest = _coarse_stat(Z, mtn, args.ridge_pct, args.ridge_dilate_km, med_km)\n"
        "    ft_field = floor_target(crest, args.floor_lo, args.floor_hi, args.ridge_lo, args.ridge_hi)\n"
        "    ft_field_precap = ft_field\n"
        "    if args.floor_crest_cap > 0:\n"
        "        # [v4] R117-7 mirror: an interior floor TARGET must not exceed its enclosing ridges -- cap it at\n"
        "        # floor_crest_cap x the same local crest field (an LP component with crest p90 1,118 m got a\n"
        "        # 1,250 m target before this cap).\n"
        "        ft_field = np.minimum(ft_field, args.floor_crest_cap * crest)\n",
        "floor_crest_cap_apply")

    text = replace1(text,
        '        recs.append(dict(area_km2=round(float(areas[i - 1]), 0), ridge_crest_m=round(cr, 1),\n'
        '                         floor_p05_before_m=round(float(np.percentile(Z[m], 5)), 1),\n'
        '                         floor_p05_after_m=round(float(np.percentile(Zout[m], 5)), 1),\n'
        '                         floor_target_m=round(float(np.mean(ft_field[m])), 1),\n'
        '                         mean_lift_m=round(float(np.mean(lift[m])), 1),\n'
        '                         band="high" if cr >= band_thresh else "normal"))\n',
        '        ft_pre_m = round(float(np.mean(ft_field_precap[m])), 1)\n'
        '        ft_post_m = round(float(np.mean(ft_field[m])), 1)\n'
        '        recs.append(dict(area_km2=round(float(areas[i - 1]), 0), ridge_crest_m=round(cr, 1),\n'
        '                         floor_p05_before_m=round(float(np.percentile(Z[m], 5)), 1),\n'
        '                         floor_p05_after_m=round(float(np.percentile(Zout[m], 5)), 1),\n'
        '                         floor_target_m=ft_post_m, floor_target_precap_m=ft_pre_m,\n'
        '                         cap_changed=bool(ft_pre_m - ft_post_m > 0.5),\n'
        '                         mean_lift_m=round(float(np.mean(lift[m])), 1),\n'
        '                         band="high" if cr >= band_thresh else "normal"))\n',
        "floor_crest_cap_rec")

    # ================================================================== defect 6: below-floor / tapered report
    # (+ the floor_crest_cap summary, since both land in the same final dict assembly in interior_floor())
    text = replace1(text,
        '    report["interior"] = dict(n=int(n), n_ge_min=int((areas >= args.min_interior_km2).sum()),\n'
        '                              raised_km2=round(raised_km2, 0), max_lift_m=round(float(lift.max()), 1),\n'
        '                              blend_km=args.blend_km, coast_taper_km=args.coast_taper_km, largest=recs[:25],\n'
        '                              texture=tex_report)\n'
        '    return Zout\n',
        '    # [v4] a per-cell floor report (not a gate): how much of the interior sits below the ENFORCED local\n'
        '    # floor (should be ~0 by construction) and how much was blend/no-wall TAPERED (w x ctaper < 0.9), so\n'
        '    # the per-component floor_target_m (an unweighted mean of the untapered target) is not read alone.\n'
        '    wct = w * ctaper\n'
        '    n_interior_px = max(1, int(interior.sum()))\n'
        '    below_floor_share = round(float((interior & (Zout < 0.97 * floor_min)).sum()) / n_interior_px, 4)\n'
        '    tapered_share = round(float((interior & (wct < 0.9)).sum()) / n_interior_px, 4)\n'
        '    cap_cells_changed = int((((ft_field_precap - ft_field) > 0.5) & interior).sum()) if args.floor_crest_cap > 0 else 0\n'
        '    cap_components_changed = int(sum(1 for r in recs if r.get("cap_changed"))) if args.floor_crest_cap > 0 else 0\n'
        '    report["interior"] = dict(n=int(n), n_ge_min=int((areas >= args.min_interior_km2).sum()),\n'
        '                              raised_km2=round(raised_km2, 0), max_lift_m=round(float(lift.max()), 1),\n'
        '                              blend_km=args.blend_km, coast_taper_km=args.coast_taper_km, largest=recs[:25],\n'
        '                              texture=tex_report, below_floor_share=below_floor_share, tapered_share=tapered_share)\n'
        '    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,\n'
        '                                     components_changed=cap_components_changed)\n'
        '    return Zout\n',
        "interior_report_v4")

    # ================================================================== defect 1: stable-seed
    text = replace1(text,
        "    rng = np.random.default_rng(a.seed + (abs(hash(a.slug)) % 100000))\n",
        "    if a.stable_seed:\n"
        "        # [v4] a stable digest instead of hash(a.slug), which is salted per-process by PYTHONHASHSEED:\n"
        "        # this makes the pass-plains noise field (and nothing else) bit-identical across repeated runs\n"
        "        # with no env var needed.\n"
        "        slug_seed = int(hashlib.sha256(f\"interiors:{a.slug}\".encode()).hexdigest()[:8], 16)\n"
        "    else:\n"
        "        slug_seed = abs(hash(a.slug)) % 100000\n"
        "    rng = np.random.default_rng(a.seed + slug_seed)\n",
        "stable_seed")

    # ================================================================== defect 2: lake-r12-delta + containment
    text = replace1(text,
        "def raise_interior_lakes(Z, Z_pre, mtn_frac, cls, land, lake_id, interior, a_cell, med_km, args, report, lake_r12_all=False):\n",
        "def raise_interior_lakes(Z, Z_pre, mtn_frac, cls, land, lake_id, interior, a_cell, med_km, args, report, lake_r12_all=False,\n"
        "                         lake_r12_delta=False):\n",
        "lake_sig")

    text = replace1(text,
        '    changed = np.zeros(Z.shape, bool)\n'
        '    raised = []; conflicts = []\n'
        '    if lake_id is None or int(lake_id.max()) == 0:\n'
        '        report["interior_lakes"] = dict(n_raised=0, raised=raised, conflicts=conflicts)\n'
        '        return changed\n',
        '    changed = np.zeros(Z.shape, bool)\n'
        '    raised = []; conflicts = []; all_lakes = []\n'
        '    tot_shore_raised = 0; tot_shore_max_raise = 0.0\n'
        '    if lake_id is None or int(lake_id.max()) == 0:\n'
        '        report["interior_lakes"] = dict(n_raised=0, raised=raised, conflicts=conflicts, all_lakes=all_lakes)\n'
        '        return changed\n',
        "lake_init")

    text = replace1(text,
        '        surf = float(np.median(Z_pre[ya:yb, xa:xb][lml]))\n'
        '        new_mean = float(np.mean(Z[ya:yb, xa:xb][ring_land]))        # the RAISED surrounding-land mean\n'
        '        new_surf = new_mean - args.lake_r12_drop\n'
        '        ring_int_share = float((ring_land & interior[ya:yb, xa:xb]).sum()) / max(1, int(ring_land.sum()))\n'
        '        # a lake is an INTERIOR lake when MOST of it sits in a high-mountain neighbourhood (its mean mountain-fraction\n'
        '        # >= the sheet\'s interior threshold). A mountain-ringed lake\'s shore is itself mostly MOUNTAIN, so the ring\'s\n'
        '        # "interior" (non-mountain) share is low -- it is reported for info, NOT used as a gate (that wrongly excluded\n'
        '        # the author\'s Maris lakes 1/4/6, R123-2). A large open inland sea has a low mean mountain-fraction -> excluded.\n'
        '        # [v3] --lake-r12-all: the shore-ring land mean itself (not the lake) is the test -- R12 applies to EVERY\n'
        '        # authored lake whose shore rose, not only ones already classed \'embedded in mountains\' (the v2 defect:\n'
        '        # Maris lakes 2/3 at embedded 0.43/0.42 stayed low while their shores rose). Lakes over 10,000 km2 are\n'
        '        # reported as conflicts instead (too large to be a mountain-interior feature).\n'
        '        old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring_land]))\n'
        '        shore_rise = new_mean - old_shore_mean\n'
        '        area_km2_ = float(a_cell[lm].sum())\n'
        '        if lake_r12_all:\n'
        '            is_interior_lake = shore_rise > args.lake_r12_drop and area_km2_ <= 10000.0\n'
        '            too_big = shore_rise > args.lake_r12_drop and area_km2_ > 10000.0\n'
        '        else:\n'
        '            is_interior_lake = (embedded >= args.mf_thresh)                        # v2 rule\n'
        '            too_big = False\n',
        '        surf = float(np.median(Z_pre[ya:yb, xa:xb][lml]))\n'
        '        new_mean = float(np.mean(Z[ya:yb, xa:xb][ring_land]))        # the RAISED surrounding-land mean\n'
        '        ring_int_share = float((ring_land & interior[ya:yb, xa:xb]).sum()) / max(1, int(ring_land.sum()))\n'
        '        # a lake is an INTERIOR lake when MOST of it sits in a high-mountain neighbourhood (its mean mountain-fraction\n'
        '        # >= the sheet\'s interior threshold). A mountain-ringed lake\'s shore is itself mostly MOUNTAIN, so the ring\'s\n'
        '        # "interior" (non-mountain) share is low -- it is reported for info, NOT used as a gate (that wrongly excluded\n'
        '        # the author\'s Maris lakes 1/4/6, R123-2). A large open inland sea has a low mean mountain-fraction -> excluded.\n'
        '        # [v3] --lake-r12-all: the shore-ring land mean itself (not the lake) is the test -- R12 applies to EVERY\n'
        '        # authored lake whose shore rose, not only ones already classed \'embedded in mountains\' (the v2 defect:\n'
        '        # Maris lakes 2/3 at embedded 0.43/0.42 stayed low while their shores rose). Lakes over 10,000 km2 are\n'
        '        # reported as conflicts instead (too large to be a mountain-interior feature).\n'
        '        old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring_land]))\n'
        '        shore_rise = new_mean - old_shore_mean\n'
        '        area_km2_ = float(a_cell[lm].sum())\n'
        '        # [v4] --lake-r12-delta: R12 is LINEAR, so the correct re-set keeps the SAME ring both times:\n'
        '        # new_surface = old_surface + (ring mean AFTER - ring mean BEFORE), not (ring mean AFTER - 35 m) --\n'
        '        # the v3 rule re-derives an ABSOLUTE level from the wrong-radius ring instead of propagating the\n'
        '        # ring\'s own rise onto the lake\'s own prior surface (Maris lake 1: ring +528 m but the lake +1,345 m).\n'
        '        if lake_r12_delta:\n'
        '            new_surf = surf + shore_rise\n'
        '            is_interior_lake = shore_rise > D_LAKE_RING_RISE_MIN and area_km2_ <= 10000.0\n'
        '            too_big = shore_rise > D_LAKE_RING_RISE_MIN and area_km2_ > 10000.0\n'
        '        elif lake_r12_all:\n'
        '            new_surf = new_mean - args.lake_r12_drop\n'
        '            is_interior_lake = shore_rise > args.lake_r12_drop and area_km2_ <= 10000.0\n'
        '            too_big = shore_rise > args.lake_r12_drop and area_km2_ > 10000.0\n'
        '        else:\n'
        '            new_surf = new_mean - args.lake_r12_drop\n'
        '            is_interior_lake = (embedded >= args.mf_thresh)                        # v2 rule\n'
        '            too_big = False\n',
        "lake_r12_delta_logic")

    text = replace1(text,
        '        if new_surf <= surf + 1.0 and not too_big:\n'
        '            continue                                                  # the surrounding land did not rise above it\n'
        '        rec = dict(lake_id=int(li), old_surface_m=round(surf, 1), new_surface_m=round(new_surf, 1),\n'
        '                   surrounding_mean_m=round(new_mean, 1), embedded_mtn_frac=round(embedded, 2),\n'
        '                   ring_interior_share=round(ring_int_share, 2), area_km2=round(float(a_cell[lm].sum()), 0),\n'
        '                   yx=[int(ys.mean()), int(xs.mean())])\n'
        '        rec["shore_rise_m"] = round(shore_rise, 1)\n'
        '        if is_interior_lake:\n'
        '            Z[ya:yb, xa:xb][lml] = new_surf\n'
        '            changed[ya:yb, xa:xb] |= lml\n'
        '            raised.append(rec)\n'
        '        elif too_big:\n'
        '            rec["note"] = "shore rose but lake > 10,000 km2: reported, not raised (R121-2)"\n'
        '            conflicts.append(rec)\n'
        '        else:\n'
        '            rec["note"] = "surrounding rose but NOT an interior lake (large/open body): reported, not raised (R121-2)"\n'
        '            conflicts.append(rec)\n'
        '    report["interior_lakes"] = dict(n_raised=len(raised), rule="R12: surf = raised surrounding-land mean - 35 m",\n'
        '                                    raised=raised, conflicts=conflicts)\n'
        '    return changed\n',
        '        rec = dict(lake_id=int(li), old_surface_m=round(surf, 1), new_surface_m=round(new_surf, 1),\n'
        '                   surrounding_mean_m=round(new_mean, 1), embedded_mtn_frac=round(embedded, 2),\n'
        '                   ring_interior_share=round(ring_int_share, 2), area_km2=round(float(a_cell[lm].sum()), 0),\n'
        '                   yx=[int(ys.mean()), int(xs.mean())])\n'
        '        rec["shore_rise_m"] = round(shore_rise, 1)\n'
        '        all_lakes.append(dict(rec))    # [v4] report EVERY authored lake: old/new surface, ring rise, area\n'
        '        if new_surf <= surf + 1.0 and not too_big:\n'
        '            continue                                                  # the surrounding land did not rise above it\n'
        '        if is_interior_lake:\n'
        '            Z[ya:yb, xa:xb][lml] = new_surf\n'
        '            changed[ya:yb, xa:xb] |= lml\n'
        '            if lake_r12_delta:\n'
        '                # [v4] CONTAINMENT (part of the --lake-r12-delta fix, off otherwise -- v3\'s own rule never\n'
        '                # touched the shore): the lake\'s immediate shore (the 1-cell land ring) must stand >= 1 m\n'
        '                # above the new surface; raise exactly the shore cells that fall short, by no more than needed.\n'
        '                shore1 = ndimage.binary_dilation(lml, iterations=1) & ~lml & landl\n'
        '                short = shore1 & (Z[ya:yb, xa:xb] < new_surf + 1.0)\n'
        '                n_short = int(short.sum())\n'
        '                shore_max_raise = 0.0\n'
        '                if n_short:\n'
        '                    raise_to = new_surf + 1.0\n'
        '                    shore_max_raise = float((raise_to - Z[ya:yb, xa:xb][short]).max())\n'
        '                    Z[ya:yb, xa:xb][short] = raise_to\n'
        '                    changed[ya:yb, xa:xb] |= short\n'
        '                rec["shore_cells_raised"] = n_short\n'
        '                rec["shore_max_raise_m"] = round(shore_max_raise, 2)\n'
        '                tot_shore_raised += n_short\n'
        '                tot_shore_max_raise = max(tot_shore_max_raise, shore_max_raise)\n'
        '            raised.append(rec)\n'
        '        elif too_big:\n'
        '            rec["note"] = "shore rose but lake > 10,000 km2: reported, not raised (R121-2)"\n'
        '            conflicts.append(rec)\n'
        '        else:\n'
        '            rec["note"] = "surrounding rose but NOT an interior lake (large/open body): reported, not raised (R121-2)"\n'
        '            conflicts.append(rec)\n'
        '    rule = ("R12 delta [v4]: surf = old surf + (ring mean after - ring mean before), same ring" if lake_r12_delta\n'
        '            else "R12: surf = raised surrounding-land mean - 35 m")\n'
        '    report["interior_lakes"] = dict(n_raised=len(raised), rule=rule, raised=raised, conflicts=conflicts,\n'
        '                                    all_lakes=all_lakes,\n'
        '                                    containment=dict(total_shore_cells_raised=tot_shore_raised,\n'
        '                                                     max_shore_raise_m=round(tot_shore_max_raise, 2)))\n'
        '    return changed\n',
        "lake_tail_v4")

    text = replace1(text,
        "        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,\n"
        "                                            lake_r12_all=a.lake_r12_all)\n",
        "        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,\n"
        "                                            lake_r12_all=a.lake_r12_all, lake_r12_delta=a.lake_r12_delta)\n",
        "lake_call")

    # ================================================================== defect 4: outlet-fill-spill (+ shared carve helper)
    text = replace1(text,
        "def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None):\n",
        "def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,\n"
        "                  basins_raster=None, lake_id=None):\n",
        "basin_outlets_sig_v4")

    text = replace1(text,
        "    carved = []; skipped = []; unoutleted = []\n"
        "    for b in cand:\n",
        "    carved = []; skipped = []; unoutleted = []; filled = []\n"
        "    basin_lab_full = None\n"
        "    if args.outlet_fill_spill and basins_raster is not None:\n"
        "        # basins_raster: 1 Riftlands sub-basin, 2 endorheic basin (the INTEGRITY producer's OWN sanctioning,\n"
        "        # a separate mechanism from our --keep-endorheic choice here), 3 unresolved -- any of the three is\n"
        "        # a closed depression whose extent we must exclude from the fill-spill target search\n"
        "        basin_lab_full, _n_basin_lab = ndimage.label(basins_raster > 0)\n"
        "\n"
        "    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_):\n"
        "        \"\"\"[v4] shared graded-valley carve (factored out of the per-basin loop so --outlet-fill-spill can\n"
        "        reuse it): descends the thalweg monotonically from floor_ to tgt_z_ along path_, with graded banks\n"
        "        / side walls exactly as the normal outlet carve.\"\"\"\n"
        "        npath_ = len(path_)\n"
        "        if args.outlet_side_deg > 0:\n"
        "            relief_b = float(np.max(Zc_[landc_])) - floor_ if landc_.any() else 0.0\n"
        "            side_reach_km_b = max(side_reach_km, 1.2 * relief_b / max(tan_deg, 1e-6) / 1000.0)\n"
        "            side_half_km_b = args.outlet_w_km + side_reach_km_b\n"
        "            side_half_b = max(half, int(round(side_half_km_b / med_km)))\n"
        "        else:\n"
        "            side_half_km_b = side_half_km; side_half_b = side_half\n"
        "        dists_ = [0.0]\n"
        "        for kk in range(1, npath_):\n"
        "            py, px = path_[kk]; qy, qx = path_[kk - 1]\n"
        "            dists_.append(dists_[-1] + float(np.hypot((py - qy) * dy, (px - qx) * dx)))\n"
        "        total_ = max(dists_[-1], 1e-6)\n"
        "        max_r_cut_km_ = 0.0\n"
        "        max_side_deg_measured_ = 0.0\n"
        "        touched_ = np.zeros(Zc_.shape, bool)   # [v4] exactly the cells THIS carve actually lowered\n"
        "        for kk, (py, px) in enumerate(path_):\n"
        "            thal = floor_ + (tgt_z_ - floor_) * (dists_[kk] / total_)\n"
        "            hw = side_half_b if args.outlet_side_deg > 0 else half\n"
        "            y1 = max(0, py - hw); y2 = min(Zc_.shape[0], py + hw + 1)\n"
        "            x1 = max(0, px - hw); x2 = min(Zc_.shape[1], px + hw + 1)\n"
        "            yy, xx = np.meshgrid(np.arange(y1, y2), np.arange(x1, x2), indexing=\"ij\")\n"
        "            r_km = np.hypot((yy - py) * dy, (xx - px) * dx)\n"
        "            sub = Zc_[y1:y2, x1:x2]\n"
        "            if args.outlet_side_deg > 0:\n"
        "                edge_level = thal + args.outlet_bank_slope * args.outlet_w_km * 1000.0\n"
        "                side_m = np.maximum(0.0, (r_km - args.outlet_w_km) * 1000.0)\n"
        "                lvl = np.where(r_km <= args.outlet_w_km, thal + args.outlet_bank_slope * r_km * 1000.0,\n"
        "                              edge_level + side_m * tan_deg)\n"
        "                within = (r_km <= side_half_km_b) & landc_[y1:y2, x1:x2]\n"
        "            else:\n"
        "                lvl = thal + args.outlet_bank_slope * r_km * 1000.0\n"
        "                within = (r_km <= args.outlet_w_km) & landc_[y1:y2, x1:x2]\n"
        "            cut_here = within & (sub > lvl)\n"
        "            newsub = np.where(cut_here, np.maximum(lvl, sub - args.outlet_max_cut), sub)\n"
        "            final_local = np.minimum(sub, newsub)\n"
        "            if cut_here.any():\n"
        "                touched_[y1:y2, x1:x2] |= cut_here\n"
        "                max_r_cut_km_ = max(max_r_cut_km_, float(r_km[cut_here].max()))\n"
        "                if args.outlet_side_deg > 0:\n"
        "                    uncapped = cut_here & (r_km > args.outlet_w_km) & (np.abs(final_local - lvl) < 1.0)\n"
        "                    if uncapped.any() and final_local.shape[0] > 2 and final_local.shape[1] > 2:\n"
        "                        gy_, gx_ = np.gradient(final_local, dy * 1000.0, dx * 1000.0)\n"
        "                        deg_field = np.degrees(np.arctan(np.hypot(gy_, gx_)))\n"
        "                        inner = np.zeros_like(uncapped); inner[1:-1, 1:-1] = True\n"
        "                        um = uncapped & inner\n"
        "                        if um.any():\n"
        "                            max_side_deg_measured_ = max(max_side_deg_measured_, float(np.percentile(deg_field[um], 95)))\n"
        "            Zc_[y1:y2, x1:x2] = final_local\n"
        "        return npath_, total_, max_r_cut_km_, max_side_deg_measured_, touched_\n"
        "\n"
        "    def _enforce_slope_corridor(Zc_, touched_, landc_, deg_limit, max_iter=200):\n"
        "        \"\"\"[v4] --outlet-slope-limit, run PER OUTLET right after its own carve: inside the corridor\n"
        "        (exactly the cells THIS carve changed, dilated by 3 cells), iteratively LOWER (never raise) any\n"
        "        cell whose slope to a lower neighbour exceeds deg_limit (physical units) until none does or\n"
        "        max_iter passes. Mutates Zc_ in place (a view into Z). Returns (iterations, cells_lowered,\n"
        "        max_lower_m, max_slope_after_deg).\"\"\"\n"
        "        corridor = ndimage.binary_dilation(touched_, iterations=3) & landc_\n"
        "        offsets = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)]\n"
        "        if not corridor.any():\n"
        "            return 0, 0, 0.0, 0.0\n"
        "        tan_lim = float(np.tan(np.radians(deg_limit)))\n"
        "        hh, ww = Zc_.shape\n"
        "        n_lowered_total = 0\n"
        "        max_lower_m = 0.0\n"
        "        it_ = 0\n"
        "        for it_ in range(1, max_iter + 1):\n"
        "            newZ = Zc_.copy()\n"
        "            any_change = False\n"
        "            for oy_, ox_ in offsets:\n"
        "                dist_m = float(np.hypot(oy_ * dy, ox_ * dx)) * 1000.0\n"
        "                if dist_m <= 0:\n"
        "                    continue\n"
        "                maxdiff = dist_m * tan_lim\n"
        "                shifted = np.full((hh, ww), np.nan)\n"
        "                ys0, ys1 = max(0, -oy_), hh - max(0, oy_)\n"
        "                xs0, xs1 = max(0, -ox_), ww - max(0, ox_)\n"
        "                yd0, yd1 = max(0, oy_), hh - max(0, -oy_)\n"
        "                xd0, xd1 = max(0, ox_), ww - max(0, -ox_)\n"
        "                shifted[yd0:yd1, xd0:xd1] = Zc_[ys0:ys1, xs0:xs1]\n"
        "                excess = corridor & ~np.isnan(shifted) & (shifted < Zc_) & ((Zc_ - shifted) > maxdiff)\n"
        "                if excess.any():\n"
        "                    cap = shifted + maxdiff\n"
        "                    newZ = np.where(excess, np.minimum(newZ, cap), newZ)\n"
        "                    any_change = True\n"
        "            moved = corridor & (newZ < Zc_ - 1e-6)\n"
        "            if moved.any():\n"
        "                n_lowered_total += int(moved.sum())\n"
        "                max_lower_m = max(max_lower_m, float((Zc_ - newZ)[moved].max()))\n"
        "            Zc_[...] = newZ\n"
        "            if not any_change:\n"
        "                break\n"
        "        max_slope_after = 0.0\n"
        "        for oy_, ox_ in offsets:\n"
        "            dist_m = float(np.hypot(oy_ * dy, ox_ * dx)) * 1000.0\n"
        "            if dist_m <= 0:\n"
        "                continue\n"
        "            shifted = np.full((hh, ww), np.nan)\n"
        "            ys0, ys1 = max(0, -oy_), hh - max(0, oy_)\n"
        "            xs0, xs1 = max(0, -ox_), ww - max(0, ox_)\n"
        "            yd0, yd1 = max(0, oy_), hh - max(0, -oy_)\n"
        "            xd0, xd1 = max(0, ox_), ww - max(0, -ox_)\n"
        "            shifted[yd0:yd1, xd0:xd1] = Zc_[ys0:ys1, xs0:xs1]\n"
        "            m = corridor & ~np.isnan(shifted) & (shifted < Zc_)\n"
        "            if m.any():\n"
        "                deg = np.degrees(np.arctan((Zc_[m] - shifted[m]) / dist_m))\n"
        "                max_slope_after = max(max_slope_after, float(deg.max()))\n"
        "        return it_, n_lowered_total, round(max_lower_m, 1), round(max_slope_after, 1)\n"
        "\n"
        "    for b in cand:\n",
        "basin_outlets_setup_v4")

    text = replace1(text,
        '        tgt_z = float(Zc[path[-1]])\n'
        '        npath = len(path)\n'
        '        if args.outlet_side_deg > 0:\n'
        '            relief_b = float(np.max(Zc[landc])) - floor if landc.any() else 0.0\n'
        '            side_reach_km_b = max(side_reach_km, 1.2 * relief_b / max(tan_deg, 1e-6) / 1000.0)\n'
        '            side_half_km_b = args.outlet_w_km + side_reach_km_b\n'
        '            side_half_b = max(half, int(round(side_half_km_b / med_km)))\n'
        '        else:\n'
        '            side_half_km_b, side_half_b = side_half_km, side_half\n'
        '        # cumulative along-path distance (km) for a smoother descent on anisotropic grids\n'
        '        dists = [0.0]\n'
        '        for kk in range(1, npath):\n'
        '            py, px = path[kk]; qy, qx = path[kk - 1]\n'
        '            dists.append(dists[-1] + float(np.hypot((py - qy) * dy, (px - qx) * dx)))\n'
        '        total = max(dists[-1], 1e-6)\n'
        '        # build a thalweg level per path cell: a monotone descent from the basin floor to the exterior target\n'
        '        max_r_cut_km = 0.0\n'
        '        max_side_deg_measured = 0.0\n'
        '        for kk, (py, px) in enumerate(path):\n'
        '            thal = floor + (tgt_z - floor) * (dists[kk] / total)\n'
        '            hw = side_half_b if args.outlet_side_deg > 0 else half\n'
        '            y1 = max(0, py - hw); y2 = min(Zc.shape[0], py + hw + 1)\n'
        '            x1 = max(0, px - hw); x2 = min(Zc.shape[1], px + hw + 1)\n'
        '            yy, xx = np.meshgrid(np.arange(y1, y2), np.arange(x1, x2), indexing="ij")\n'
        '            r_km = np.hypot((yy - py) * dy, (xx - px) * dx)\n'
        '            sub = Zc[y1:y2, x1:x2]\n'
        '            if args.outlet_side_deg > 0:\n'
        '                # [v3] a graded side wall beyond the half-width, rising at outlet_side_deg from the floor edge,\n'
        '                # clamped to not exceed the ORIGINAL surface (so it only ever cuts, never raises) -- it widens\n'
        '                # with depth because the fixed-angle cone meets higher ground farther out.\n'
        '                edge_level = thal + args.outlet_bank_slope * args.outlet_w_km * 1000.0\n'
        '                side_m = np.maximum(0.0, (r_km - args.outlet_w_km) * 1000.0)\n'
        '                lvl = np.where(r_km <= args.outlet_w_km, thal + args.outlet_bank_slope * r_km * 1000.0,\n'
        '                              edge_level + side_m * tan_deg)\n'
        '                within = (r_km <= side_half_km_b) & landc[y1:y2, x1:x2]\n'
        '            else:\n'
        '                lvl = thal + args.outlet_bank_slope * r_km * 1000.0   # v2: banks rise away from the thalweg\n'
        '                within = (r_km <= args.outlet_w_km) & landc[y1:y2, x1:x2]\n'
        '            # lower to the valley profile where the ground is higher; never cut below the thalweg - outlet_max_cut,\n'
        '            # never RAISE ground\n'
        '            cut_here = within & (sub > lvl)\n'
        '            newsub = np.where(cut_here, np.maximum(lvl, sub - args.outlet_max_cut), sub)\n'
        '            final_local = np.minimum(sub, newsub)\n'
        '            if cut_here.any():\n'
        '                max_r_cut_km = max(max_r_cut_km, float(r_km[cut_here].max()))\n'
        '                if args.outlet_side_deg > 0:\n'
        '                    # [v3] measure the REALISED slope from the actual local gradient of the carved surface\n'
        '                    # (not a rise-over-run-from-origin guess): restricted to the outer annulus where the cut\n'
        '                    # followed the design cone exactly (i.e. not safety-capped at outlet_max_cut).\n'
        '                    uncapped = cut_here & (r_km > args.outlet_w_km) & (np.abs(final_local - lvl) < 1.0)\n'
        '                    if uncapped.any() and final_local.shape[0] > 2 and final_local.shape[1] > 2:\n'
        '                        gy_, gx_ = np.gradient(final_local, dy * 1000.0, dx * 1000.0)\n'
        '                        deg_field = np.degrees(np.arctan(np.hypot(gy_, gx_)))\n'
        '                        inner = np.zeros_like(uncapped); inner[1:-1, 1:-1] = True   # gradient edge cells are unreliable\n'
        '                        um = uncapped & inner\n'
        '                        if um.any():\n'
        '                            max_side_deg_measured = max(max_side_deg_measured, float(np.percentile(deg_field[um], 95)))\n'
        '            Zc[y1:y2, x1:x2] = final_local\n'
        '        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())\n',
        '        tgt_z = float(Zc[path[-1]])\n'
        '        npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)\n'
        '        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())\n',
        "carve_inline_to_helper")

    # [v4] --outlet-slope-limit runs PER OUTLET right here, on exactly the cells THIS carve touched (never a
    # guessed radius or an axis-aligned bbox, which would sweep in unrelated natural terrain on a long/winding path)
    text = replace1(text,
        '        if args.outlet_side_deg > 0:\n'
        '            crec["side_deg_design"] = round(args.outlet_side_deg, 1)\n'
        '            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)\n'
        '            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)\n'
        '        carved.append(crec)\n',
        '        if args.outlet_side_deg > 0:\n'
        '            crec["side_deg_design"] = round(args.outlet_side_deg, 1)\n'
        '            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)\n'
        '            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)\n'
        '        if args.outlet_slope_limit > 0:\n'
        '            sl_it, sl_n, sl_maxlow, sl_after = _enforce_slope_corridor(Zc, touched, landc, args.outlet_slope_limit)\n'
        '            crec["slope_limit_iterations"] = sl_it\n'
        '            crec["slope_limit_cells_lowered"] = sl_n\n'
        '            crec["slope_limit_max_lower_m"] = sl_maxlow\n'
        '            crec["max_side_slope_deg_after"] = sl_after\n'
        '        carved.append(crec)\n',
        "carved_slope_limit")

    text = replace1(text,
        '            if not path:\n'
        '                area_ok = b["area_km2"] >= args.basin_min_km2\n'
        '                is_exempt_basin = (gsy, gsx) in keep_sinks\n'
        '                rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),\n'
        '                          reason="no path to ocean or lower exterior found (even widened x%d)" % (2 ** tries))\n'
        '                skipped.append(rec)\n'
        '                if area_ok and not is_exempt_basin:\n'
        '                    unoutleted.append(rec)\n'
        '                continue\n',
        '            if not path:\n'
        '                filled_rec = None\n'
        '                if args.outlet_fill_spill and basin_lab_full is not None:\n'
        '                    # [v4] --outlet-fill-spill: no path to the sea or lower exterior even widened -- the\n'
        '                    # basin sits below its only nearby water body (e.g. a great lake) so nothing qualifies\n'
        '                    # as a "lower" target. Find the NEAREST (lowest-barrier, via the same minimax search\n'
        '                    # as a normal outlet -- NOT a global elevation argmin, which would jump to an unrelated\n'
        '                    # distant low point) reachable lake, sea, or exterior land BELOW this basin\'s own\n'
        '                    # floor; fill the basin to that target\'s level + spill_margin_m as a sediment plain,\n'
        '                    # then carve the outlet from that raised floor toward it.\n'
        '                    blab_id = int(basin_lab_full[gsy, gsx])\n'
        '                    if blab_id > 0:\n'
        '                        this_basin_crop = (basin_lab_full[ya:yb, xa:xb] == blab_id)\n'
        '                        lake_crop = (lake_id[ya:yb, xa:xb] > 0) if lake_id is not None else np.zeros(Zc.shape, bool)\n'
        '                        sea_crop = sea_mask[ya:yb, xa:xb] if sea_mask is not None else np.zeros(Zc.shape, bool)\n'
        '                        cand_mask = (~this_basin_crop) & (lake_crop | sea_crop | (landc & (Zc < floor)))\n'
        '                        start2 = np.zeros(Zc.shape, bool); start2[sy, sx] = True\n'
        '                        path2 = _dijkstra_saddle(Zc, start2, cand_mask, cap_px=None) if cand_mask.any() else None\n'
        '                        if path2:\n'
        '                            ty, tx = path2[-1]\n'
        '                            target_level = float(Zc[ty, tx])\n'
        '                            spill_level = target_level + args.spill_margin_m\n'
        '                            fillm = this_basin_crop & (Zc < spill_level)\n'
        '                            if fillm.any():\n'
        '                                depth_m = spill_level - Zc[fillm]\n'
        '                                fill_area_km2 = float(a_cell[ya:yb, xa:xb][fillm].sum())\n'
        '                                fill_vol_km3 = float((depth_m / 1000.0 * a_cell[ya:yb, xa:xb][fillm]).sum())\n'
        '                                max_raise = float(depth_m.max())\n'
        '                                Zc[fillm] = spill_level\n'
        '                                # the carve reuses the SAME path2 (found pre-fill): it overwrites the\n'
        '                                # thalweg by interpolated level regardless of the path cells\' prior\n'
        '                                # elevation, so re-routing after the fill is unnecessary (path2 is\n'
        '                                # already known truthy from the check above)\n'
        '                                if path2:\n'
        '                                    npath2, total2, _mrc2, mside2, touched2 = _carve_path(Zc, landc, path2,\n'
        '                                                                                          spill_level, target_level)\n'
        '                                    filled_rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0),\n'
        '                                                      floor_m=round(floor, 1), spill_level_m=round(spill_level, 1),\n'
        '                                                      target_level_m=round(target_level, 1),\n'
        '                                                      fill_area_km2=round(fill_area_km2, 0),\n'
        '                                                      fill_volume_km3=round(fill_vol_km3, 3),\n'
        '                                                      max_raise_m=round(max_raise, 1),\n'
        '                                                      outlet_path_cells=int(npath2), outlet_path_km=round(total2, 1),\n'
        '                                                      max_side_slope_deg_measured=round(mside2, 1))\n'
        '                                    if args.outlet_slope_limit > 0:\n'
        '                                        sl_it2, sl_n2, sl_maxlow2, sl_after2 = _enforce_slope_corridor(\n'
        '                                            Zc, touched2, landc, args.outlet_slope_limit)\n'
        '                                        filled_rec["slope_limit_iterations"] = sl_it2\n'
        '                                        filled_rec["slope_limit_cells_lowered"] = sl_n2\n'
        '                                        filled_rec["slope_limit_max_lower_m"] = sl_maxlow2\n'
        '                                        filled_rec["max_side_slope_deg_after"] = sl_after2\n'
        '                if filled_rec is not None:\n'
        '                    Z[ya:yb, xa:xb] = Zc\n'
        '                    filled.append(filled_rec)\n'
        '                    continue\n'
        '                area_ok = b["area_km2"] >= args.basin_min_km2\n'
        '                is_exempt_basin = (gsy, gsx) in keep_sinks\n'
        '                rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),\n'
        '                          reason="no path to ocean or lower exterior found (even widened x%d)" % (2 ** tries))\n'
        '                skipped.append(rec)\n'
        '                if area_ok and not is_exempt_basin:\n'
        '                    unoutleted.append(rec)\n'
        '                continue\n',
        "outlet_fill_spill")

    # NOTE (reported, not fixed): read_basins()'s v3 derive_full backstop recovers raster value 3 (UNRESOLVED)
    # only, when the JSON worst[] list (top-40 by volume) truncates a basin out. A basin the integrity producer
    # itself already sanctioned as "endorheic" (raster value 2) can ALSO drop out of worst[] under a different
    # Pass-A surface -- a broadened scan (tried: ndimage.label(np.isin(braw, (2, 3)))) was REJECTED: value-2 cells
    # span many unrelated sanctioned basins sheet-wide, and naive connected-component labeling merges them into one
    # artificial blob (measured: a 120,075 px component swallowing the 3,754 km2 target basin, 32x too large).
    # Left as v3's behaviour; see the report for the production-run consequence and options.

    text = replace1(text,
        '    report["basin_outlets"] = dict(n_candidates=len(cand), n_carved=len(carved), n_kept_endorheic=len(keep_sinks),\n'
        '                                   carved=carved[:30], skipped=skipped[:20])\n'
        '    if args.outlet_to_sea:\n'
        '        report["basin_outlets"]["unoutleted"] = unoutleted\n'
        '        report["basin_outlets"]["outlets_complete"] = gate_outlets_complete\n'
        '        if args.outlet_side_deg > 0:\n'
        '            sides = [c.get("max_side_slope_deg_measured", 0.0) for c in carved]\n'
        '            report["basin_outlets"]["max_side_slope_deg_overall"] = round(max(sides), 1) if sides else 0.0\n'
        '            report["basin_outlets"]["side_slope_gate_ok"] = bool(not sides or max(sides) <= args.outlet_side_deg + 2.0)\n'
        '    return Z.astype(np.float32)\n',
        '    report["basin_outlets"] = dict(n_candidates=len(cand), n_carved=len(carved), n_kept_endorheic=len(keep_sinks),\n'
        '                                   carved=carved[:30], skipped=skipped[:20], filled=filled[:20])\n'
        '    if args.outlet_to_sea:\n'
        '        report["basin_outlets"]["unoutleted"] = unoutleted\n'
        '        report["basin_outlets"]["outlets_complete"] = gate_outlets_complete\n'
        '        if args.outlet_side_deg > 0:\n'
        '            sides = [c.get("max_side_slope_deg_measured", 0.0) for c in carved] + \\\n'
        '                    [f.get("max_side_slope_deg_measured", 0.0) for f in filled]\n'
        '            report["basin_outlets"]["max_side_slope_deg_overall"] = round(max(sides), 1) if sides else 0.0\n'
        '            report["basin_outlets"]["side_slope_gate_ok"] = bool(not sides or max(sides) <= args.outlet_side_deg + 2.0)\n'
        '        if args.outlet_slope_limit > 0:\n'
        '            # [v4] --outlet-slope-limit was enforced PER OUTLET, right after each one\'s own carve (on\n'
        '            # exactly the cells it changed -- see _enforce_slope_corridor); this is the sheet-wide summary.\n'
        '            recs_sl = carved + filled\n'
        '            afters = [r_.get("max_side_slope_deg_after", 0.0) for r_ in recs_sl]\n'
        '            lowered = [r_.get("slope_limit_cells_lowered", 0) for r_ in recs_sl]\n'
        '            maxlow = [r_.get("slope_limit_max_lower_m", 0.0) for r_ in recs_sl]\n'
        '            report["basin_outlets"]["outlet_slope_limit"] = dict(\n'
        '                deg_limit=args.outlet_slope_limit, n_outlets=len(recs_sl),\n'
        '                total_cells_lowered=int(sum(lowered)), max_lower_m=round(max(maxlow), 1) if maxlow else 0.0,\n'
        '                max_slope_after_deg_overall=round(max(afters), 1) if afters else 0.0,\n'
        '                gate_ok=bool(not afters or max(afters) <= args.outlet_slope_limit + 2.0))\n'
        '    return Z.astype(np.float32)\n',
        "basin_outlets_report_v4")

    # (--outlet-slope-limit, defect 5, is enforced PER OUTLET inside basin_outlets()'s own loop -- see
    # "basin_outlets_setup_v4" (_enforce_slope_corridor) and "carved_slope_limit" / the fill-spill branch above --
    # not as a separate sheet-wide function, so no edit is needed here.)

    # ================================================================== CLI flags
    text = replace1(text,
        '    ap.add_argument("--lake-r12-all", action="store_true",\n'
        '                    help="[v3] re-apply R12 to EVERY lake whose shore-ring land mean rose > lake-r12-drop (except > 10,000 km2)")\n'
        '    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")\n',
        '    ap.add_argument("--lake-r12-all", action="store_true",\n'
        '                    help="[v3] re-apply R12 to EVERY lake whose shore-ring land mean rose > lake-r12-drop (except > 10,000 km2)")\n'
        '    ap.add_argument("--lake-r12-delta", action="store_true",\n'
        '                    help="[v4] re-set a raised lake by DELTA (new_surface = old_surface + ring-mean-after - "\n'
        '                         "ring-mean-before, the SAME ring both times -- R12 is linear) instead of v3\'s "\n'
        '                         "(ring-mean-after - 35 m); applies where the ring rose > 10 m; lakes > 10,000 km2 "\n'
        '                         "are reported as conflicts, not changed")\n'
        '    ap.add_argument("--floor-crest-cap", type=float, default=D_FLOOR_CREST_CAP,\n'
        '                    help="[v4] cap the enforced interior floor at this fraction of the local crest field (0 = off)")\n'
        '    ap.add_argument("--outlet-fill-spill", action="store_true",\n'
        '                    help="[v4] when a closed basin has no path to the sea or lower exterior even widened, fill it "\n'
        '                         "to its spill level (nearest reachable lake surface or exterior land, + spill-margin-m) "\n'
        '                         "as a sediment plain, then carve the outlet toward that water body or land")\n'
        '    ap.add_argument("--spill-margin-m", type=float, default=D_SPILL_MARGIN_M,\n'
        '                    help="[v4] --outlet-fill-spill: fill to the spill level plus this margin")\n'
        '    ap.add_argument("--outlet-slope-limit", type=float, default=D_OUTLET_SLOPE_LIMIT_DEG,\n'
        '                    help="[v4] inside each carved outlet corridor, iteratively LOWER (never raise) any cell "\n'
        '                         "whose slope to a lower neighbour exceeds this many degrees (0 = off)")\n'
        '    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")\n',
        "cli_flags_v4")

    text = replace1(text,
        '    ap.add_argument("--seed", type=int, default=SEED)\n',
        '    ap.add_argument("--seed", type=int, default=SEED)\n'
        '    ap.add_argument("--stable-seed", action="store_true",\n'
        '                    help="[v4] seed the pass-plains noise with a stable sha256 digest of the slug instead of "\n'
        '                         "hash(a.slug) (PYTHONHASHSEED-salted); proves bit-identical across repeated runs")\n',
        "cli_stable_seed")

    # ================================================================== main(): wire basins_raster, lake_id, slope-limit
    text = replace1(text,
        '        keep = endorheic_balance(basins, a.l8, a.slug, land, area, dy, dx, a.keep_endorheic, report)\n'
        '        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None\n'
        '        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask)\n',
        '        keep = endorheic_balance(basins, a.l8, a.slug, land, area, dy, dx, a.keep_endorheic, report)\n'
        '        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None\n'
        '        basins_raster = None\n'
        '        if a.outlet_fill_spill:\n'
        '            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)\n'
        '            if bfile is not None:\n'
        '                braw = np.load(bfile)\n'
        '                if braw.shape == full_shape:\n'
        '                    basins_raster = crop(braw)\n'
        '                elif braw.shape == (H, W):\n'
        '                    basins_raster = braw\n'
        '        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,\n'
        '                          basins_raster=basins_raster, lake_id=lake_id)\n',
        "main_wire_v4")

    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    text = build()
    OUT.write_text(text, encoding="utf-8", newline="")
    out_sha = sha_text(text)
    print(f"src_sha256={SRC_SHA_EXPECTED}")
    print(f"out_sha256={out_sha}")
    print(f"wrote {OUT}")

    if a.check:
        import subprocess
        r = subprocess.run([sys.executable, "-c", f"import ast; ast.parse(open(r'{OUT}', encoding='utf-8').read())"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout); print(r.stderr)
            raise SystemExit("REFUSED: v4 does not parse as valid Python")
        print("ast.parse OK")


if __name__ == "__main__":
    main()
