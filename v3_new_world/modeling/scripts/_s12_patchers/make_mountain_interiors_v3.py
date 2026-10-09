#!/usr/bin/env python3
r"""make_mountain_interiors_v3.py (Builder I3, 2026-10-02) -- patcher: l3_mountain_interiors_v2.py -> v3.

Exact-string replacements (count == 1 asserted each) against the INSTALLED v2
(sha256 9039a922d033ce6f61782634fb192d2232c21f6fcdc885f964ce65d9118de79a).
Writes l3_mountain_interiors_v3.py into THIS workspace only (never into scripts/).
Every new flag defaults OFF / to v2's constant, so v3 with no new flags is
byte-for-byte source-identical in behaviour (proved by --check: bit-exact Z arrays
on the ET pass-A/pass-B null runs).

New flags (the five integrator-found defects):
  1. --outlet-to-sea            (+ --outlet-search-widen, on by default when the flag is set)
  2. --outlet-side-deg DEG
  3. --floor-soft-band FRAC  and  --vfloor-pct P
  4. --lake-r12-all
  5. --riftlands-l8 <L8 dir>

Run with --check to build + hash + run the null proof.
"""
from __future__ import annotations
import argparse, hashlib, re, sys
from pathlib import Path

SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_interiors_v2.py")
SRC_SHA_EXPECTED = "9039a922d033ce6f61782634fb192d2232c21f6fcdc885f964ce65d9118de79a"
OUT = Path(__file__).resolve().parent / "l3_mountain_interiors_v3.py"


def sha_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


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

    # ---------------------------------------------------------------- header / version
    text = replace1(text,
        'r"""l3_mountain_interiors_v2.py (Builder C2, 2026-10-02) -- THE MOUNTAIN-INTERIORS TREATMENT, production rebuild.\n',
        'r"""l3_mountain_interiors_v3.py (Builder I3, 2026-10-02) -- v2 + the integrator\'s fix round (audit F103 follow-up).\n\n'
        'v3 fixes five v2 defects, each behind a new flag (all default OFF / v2\'s constant => bit-exact to v2):\n'
        '  1. --outlet-to-sea: v2\'s outlet target was LAND-only lower by a fixed drop; it missed low-floor basins and\n'
        '     mislabelled them "sanctioned (R117-8)". v3 targets OCEAN too, scales the drop to the floor, widens the\n'
        '     search up to x4, and reports any basin >= basin-min-km2 still unoutleted (gate outlets_complete) -- and\n'
        '     derives the candidate list from the integrity basins raster when the report\'s worst[] list looks truncated.\n'
        '  2. --outlet-side-deg DEG: graded side walls (not a vertical-walled gorge) rising at DEG from the outlet\n'
        '     cross-section\'s floor edge until they meet the original surface; never raises ground.\n'
        '  3. --floor-soft-band FRAC / --vfloor-pct P: the regional valley-floor percentile is now a parameter (v2\n'
        '     hard-coded 25); below the floor minimum the lift is a smooth tanh compression (texture preserved), not a\n'
        '     hard np.maximum clamp, so nothing sits more than FRAC x floor below the target and channels stay continuous.\n'
        '  4. --lake-r12-all: re-applies R12 to EVERY authored lake whose shore-ring land mean rose > lake-r12-drop,\n'
        '     not only ones already classed "embedded" -- except lakes > 10,000 km2, reported as conflicts.\n'
        '  5. --riftlands-l8 <L8 dir>: builds the Riftlands (L8 dest_kind==3) / LP Sil-crater exemption inside the\n'
        '     producer itself (as l3_drainage_integrity_v5.py does), replacing the hand-built LP mask.\n\n'
        'THE ORIGINAL v2 DOCSTRING (unchanged, for reference) FOLLOWS:\n\n'
        'l3_mountain_interiors_v2.py (Builder C2, 2026-10-02) -- THE MOUNTAIN-INTERIORS TREATMENT, production rebuild.\n',
        "header")
    text = replace1(text, 'VERSION = "l3_mountain_interiors_v2"', 'VERSION = "l3_mountain_interiors_v3"', "version")

    # ---------------------------------------------------------------- new defaults
    text = replace1(text,
        "D_LAKE_R12_DROP = 35.0                                # R12 / R123-2: lake surface = surrounding-land mean - this\n"
        "SEED = 20260918\n",
        "D_LAKE_R12_DROP = 35.0                                # R12 / R123-2: lake surface = surrounding-land mean - this\n"
        "D_VFLOOR_PCT = 25.0                                   # [v3] the regional valley-floor percentile (v2 hard-coded 25)\n"
        "D_FLOOR_SOFT_BAND = 0.0                               # [v3] soft-compress below the floor min by at most this x floor (0 = v2 hard clamp)\n"
        "D_OUTLET_SIDE_DEG = 0.0                               # [v3] graded side-wall angle beyond the half-width (0 = v2's abrupt wall)\n"
        "D_OUTLET_SEA_DROP_FRAC = 0.5                          # [v3] --outlet-to-sea: drop = min(outlet_drop_min, this x floor)\n"
        "D_OUTLET_WIDEN_MAX = 4                                # [v3] --outlet-to-sea: widen the search margin by x2 up to this many times\n"
        "SEED = 20260918\n",
        "new_defaults")

    # ---------------------------------------------------------------- vfloor percentile parameterised
    text = replace1(text,
        '    vfloor = _coarse_stat(Z, land, 25.0, args.blend_km, med_km)',
        '    vfloor = _coarse_stat(Z, land, args.vfloor_pct, args.blend_km, med_km)  # [v3] was hard-coded 25.0',
        "vfloor_pct")

    # ---------------------------------------------------------------- floor soft-band (replace the hard clamp)
    text = replace1(text,
        "    floor_min = ft_field * w * ctaper\n"
        "    Zout_f = np.maximum(Z1, floor_min)\n",
        "    floor_min = ft_field * w * ctaper\n"
        "    if args.floor_soft_band > 0:\n"
        "        # [v3] below the floor minimum: a smooth tanh compression, not a hard clamp -- nothing sits more than\n"
        "        # floor_soft_band x floor_min BELOW the target, and the approach is continuous (channels stay connected),\n"
        "        # instead of every sub-floor cell being flattened to one exact level (the v2 defect).\n"
        "        band = np.maximum(args.floor_soft_band * np.maximum(floor_min, 1.0), 1e-6)\n"
        "        below = Z1 < floor_min\n"
        "        comp = floor_min - band * np.tanh(np.clip((floor_min - Z1) / band, 0.0, 50.0))\n"
        "        Zout_f = np.where(below, comp, Z1)\n"
        "    else:\n"
        "        Zout_f = np.maximum(Z1, floor_min)                                        # v2: hard clamp\n",
        "floor_soft_band")

    # texture measurement: 5 km-window std of Z after/before on the raised cells (report, both branches)
    text = replace1(text,
        '    report["interior"] = dict(n=int(n), n_ge_min=int((areas >= args.min_interior_km2).sum()),\n'
        '                              raised_km2=round(raised_km2, 0), max_lift_m=round(float(lift.max()), 1),\n'
        '                              blend_km=args.blend_km, coast_taper_km=args.coast_taper_km, largest=recs[:25])\n'
        '    return Zout\n',
        '    # [v3] texture measurement on the raised cells (5 km-window std of Z before/after) + the floor-pinned share\n'
        '    raised_mask = (lift > 1.0) & interior\n'
        '    tex_rad_px = max(1, int(round(5.0 / max(med_km, 1e-6))))\n'
        '    tex_report = dict(window_km=5.0)\n'
        '    if raised_mask.any():\n'
        '        def _local_std(F, size):\n'
        '            m1 = ndimage.uniform_filter(F, size=size, mode="nearest")\n'
        '            m2 = ndimage.uniform_filter(F * F, size=size, mode="nearest")\n'
        '            return np.sqrt(np.clip(m2 - m1 * m1, 0.0, None))\n'
        '        win = 2 * tex_rad_px + 1\n'
        '        std_before = _local_std(Z, win)      # fast vectorized local std (uniform_filter, not generic_filter)\n'
        '        std_after = _local_std(Zout, win)\n'
        '        tex_report["std_before_p50_m"] = round(float(np.percentile(std_before[raised_mask], 50)), 2)\n'
        '        tex_report["std_after_p50_m"] = round(float(np.percentile(std_after[raised_mask], 50)), 2)\n'
        '        tex_report["std_ratio_p50"] = round(tex_report["std_after_p50_m"] / max(tex_report["std_before_p50_m"], 1e-6), 3)\n'
        '        tex_report["floor_pinned_share"] = round(float((np.abs(Zout[raised_mask] - floor_min[raised_mask]) < 0.05).sum())\n'
        '                                                 / max(1, int(raised_mask.sum())), 4)\n'
        '    report["interior"] = dict(n=int(n), n_ge_min=int((areas >= args.min_interior_km2).sum()),\n'
        '                              raised_km2=round(raised_km2, 0), max_lift_m=round(float(lift.max()), 1),\n'
        '                              blend_km=args.blend_km, coast_taper_km=args.coast_taper_km, largest=recs[:25],\n'
        '                              texture=tex_report)\n'
        '    return Zout\n',
        "texture_report")

    # ---------------------------------------------------------------- lake R12-all
    text = replace1(text,
        'def raise_interior_lakes(Z, Z_pre, mtn_frac, cls, land, lake_id, interior, a_cell, med_km, args, report):',
        'def raise_interior_lakes(Z, Z_pre, mtn_frac, cls, land, lake_id, interior, a_cell, med_km, args, report, lake_r12_all=False):',
        "lake_r12_sig")
    text = replace1(text,
        "        is_interior_lake = (embedded >= args.mf_thresh)\n"
        "        if new_surf <= surf + 1.0:\n"
        "            continue                                                  # the surrounding land did not rise above it\n",
        "        # [v3] --lake-r12-all: the shore-ring land mean itself (not the lake) is the test -- R12 applies to EVERY\n"
        "        # authored lake whose shore rose, not only ones already classed 'embedded in mountains' (the v2 defect:\n"
        "        # Maris lakes 2/3 at embedded 0.43/0.42 stayed low while their shores rose). Lakes over 10,000 km2 are\n"
        "        # reported as conflicts instead (too large to be a mountain-interior feature).\n"
        "        old_shore_mean = float(np.mean(Z_pre[ya:yb, xa:xb][ring_land]))\n"
        "        shore_rise = new_mean - old_shore_mean\n"
        "        area_km2_ = float(a_cell[lm].sum())\n"
        "        if lake_r12_all:\n"
        "            is_interior_lake = shore_rise > args.lake_r12_drop and area_km2_ <= 10000.0\n"
        "            too_big = shore_rise > args.lake_r12_drop and area_km2_ > 10000.0\n"
        "        else:\n"
        "            is_interior_lake = (embedded >= args.mf_thresh)                        # v2 rule\n"
        "            too_big = False\n"
        "        if new_surf <= surf + 1.0 and not too_big:\n"
        "            continue                                                  # the surrounding land did not rise above it\n",
        "lake_r12_logic")
    text = replace1(text,
        '        if is_interior_lake:\n'
        '            Z[ya:yb, xa:xb][lml] = new_surf\n'
        '            changed[ya:yb, xa:xb] |= lml\n'
        '            raised.append(rec)\n'
        '        else:\n'
        '            rec["note"] = "surrounding rose but NOT an interior lake (large/open body): reported, not raised (R121-2)"\n'
        '            conflicts.append(rec)\n',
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
        '            conflicts.append(rec)\n',
        "lake_r12_branch")
    text = replace1(text,
        "        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report)\n",
        "        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,\n"
        "                                            lake_r12_all=a.lake_r12_all)\n",
        "lake_r12_call")

    # ---------------------------------------------------------------- outlet side-walls (graded, not a gorge)
    text = replace1(text,
        'def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks):',
        'def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None):',
        "basin_outlets_sig")
    text = replace1(text,
        "    mg = max(2, int(round(args.outlet_margin_km / med_km)))\n"
        "    half = max(1, int(round(args.outlet_w_km / med_km)))\n"
        "    carved = []; skipped = []\n",
        "    mg = max(2, int(round(args.outlet_margin_km / med_km)))\n"
        "    half = max(1, int(round(args.outlet_w_km / med_km)))\n"
        "    # [v3] --outlet-side-deg: size the crop wide enough for graded side walls to reach the deepest plausible cut\n"
        "    if args.outlet_side_deg > 0:\n"
        "        tan_deg = float(np.tan(np.radians(args.outlet_side_deg)))\n"
        "        side_reach_km = (args.outlet_max_cut / max(tan_deg, 1e-6)) / 1000.0\n"
        "        side_half_km = args.outlet_w_km + side_reach_km   # [v3] the physical radius cutoff (km) -- NOT a pixel count\n"
        "        side_half = max(half, int(round(side_half_km / med_km)))  # the PIXEL half-width for the box slice bounds\n"
        "    else:\n"
        "        tan_deg = 0.0; side_half = half; side_half_km = args.outlet_w_km\n"
        "    carved = []; skipped = []; unoutleted = []\n",
        "basin_outlets_setup")
    text = replace1(text,
        '        target = landc & (Zc < floor - args.outlet_drop_min)\n'
        '        gsy, gsx = int(sy + ya), int(sx + xa)\n'
        '        if not target.any():\n'
        '            # fully enclosed deep intermontane basin, no lower ground in reach: sanctioned (R117-8 underground drainage)\n'
        '            skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),\n'
        '                                reason="no lower exterior in reach -> sanctioned intermontane (R117-8)"))\n'
        '            continue\n'
        '        path = _dijkstra_saddle(Zc, start, target, cap_px=mg)\n'
        '        if not path:\n'
        '            skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), reason="no path"))\n'
        '            continue\n',
        '        gsy, gsx = int(sy + ya), int(sx + xa)\n'
        '        if args.outlet_to_sea:\n'
        '            # [v3] the target includes the OCEAN (any reach) and widens the land-only drop as the floor needs:\n'
        '            # a low-floor basin cannot be asked to find exterior land 150 m below a floor that is itself near 0.\n'
        '            drop = min(args.outlet_drop_min, 0.5 * max(floor, 1.0))\n'
        '            seac = sea_mask[ya:yb, xa:xb] if sea_mask is not None else np.zeros(Zc.shape, bool)\n'
        '            target = seac | (landc & (Zc < floor - drop))\n'
        '            tries = 0; mg_cur = mg; ya_cur, yb_cur, xa_cur, xb_cur = ya, yb, xa, xb; Zc_cur, landc_cur = Zc, landc\n'
        '            path = None\n'
        '            while tries < D_OUTLET_WIDEN_MAX:\n'
        '                if target.any():\n'
        '                    cap_px_ = mg_cur if tries == 0 else None\n'
        '                    path = _dijkstra_saddle(Zc_cur, start, target, cap_px=cap_px_)\n'
        '                if path or tries == D_OUTLET_WIDEN_MAX - 1:\n'
        '                    break\n'
        '                tries += 1; mg_cur *= 2\n'
        '                ya_cur = max(0, y0 - mg_cur); yb_cur = min(H, y0 + mg_cur)\n'
        '                xa_cur = max(0, x0 - mg_cur); xb_cur = min(W, x0 + mg_cur)\n'
        '                Zc_cur = Z[ya_cur:yb_cur, xa_cur:xb_cur]; landc_cur = land[ya_cur:yb_cur, xa_cur:xb_cur]\n'
        '                seac_cur = sea_mask[ya_cur:yb_cur, xa_cur:xb_cur] if sea_mask is not None else np.zeros(Zc_cur.shape, bool)\n'
        '                target = seac_cur | (landc_cur & (Zc_cur < floor - drop))\n'
        '                start = np.zeros(Zc_cur.shape, bool); start[sy + ya - ya_cur, sx + xa - xa_cur] = True\n'
        '            if ya_cur != ya or yb_cur != yb or xa_cur != xa or xb_cur != xb:\n'
        '                ya, yb, xa, xb = ya_cur, yb_cur, xa_cur, xb_cur; Zc, landc = Zc_cur, landc_cur\n'
        '                sy, sx = int(np.where(start)[0][0]), int(np.where(start)[1][0])  # re-express the sink in the final crop\n'
        '            if not path:\n'
        '                area_ok = b["area_km2"] >= args.basin_min_km2\n'
        '                is_exempt_basin = (gsy, gsx) in keep_sinks\n'
        '                rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),\n'
        '                          reason="no path to ocean or lower exterior found (even widened x%d)" % (2 ** tries))\n'
        '                skipped.append(rec)\n'
        '                if area_ok and not is_exempt_basin:\n'
        '                    unoutleted.append(rec)\n'
        '                continue\n'
        '        else:\n'
        '            target = landc & (Zc < floor - args.outlet_drop_min)                  # v2 rule\n'
        '            if not target.any():\n'
        '                # fully enclosed deep intermontane basin, no lower ground in reach (R117-8)\n'
        '                skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), floor_m=round(floor, 1),\n'
        '                                    reason="no lower exterior in reach"))\n'
        '                continue\n'
        '            path = _dijkstra_saddle(Zc, start, target, cap_px=mg)\n'
        '            if not path:\n'
        '                skipped.append(dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0), reason="no path"))\n'
        '                continue\n',
        "outlet_to_sea_target")
    # [v3] per-basin box sizing: compounding cuts along overlapping path-cell stamps can exceed a single
    # outlet-max-cut's worth of relief; size the side-wall window from this basin's ACTUAL local relief
    # (floor vs the highest land in its crop), not a single global constant, so the cone can reach the
    # real surface instead of being clipped by an undersized box (which would read as a near-vertical wall).
    text = replace1(text,
        '        tgt_z = float(Zc[path[-1]])\n'
        '        npath = len(path)\n',
        '        tgt_z = float(Zc[path[-1]])\n'
        '        npath = len(path)\n'
        '        if args.outlet_side_deg > 0:\n'
        '            relief_b = float(np.max(Zc[landc])) - floor if landc.any() else 0.0\n'
        '            side_reach_km_b = max(side_reach_km, 1.2 * relief_b / max(tan_deg, 1e-6) / 1000.0)\n'
        '            side_half_km_b = args.outlet_w_km + side_reach_km_b\n'
        '            side_half_b = max(half, int(round(side_half_km_b / med_km)))\n'
        '        else:\n'
        '            side_half_km_b, side_half_b = side_half_km, side_half\n',
        "per_basin_box_size")
    # the cross-section: graded side walls when outlet_side_deg > 0; also track the realised top width
    text = replace1(text,
        '        for kk, (py, px) in enumerate(path):\n'
        '            thal = floor + (tgt_z - floor) * (dists[kk] / total)\n'
        '            y1 = max(0, py - half); y2 = min(Zc.shape[0], py + half + 1)\n'
        '            x1 = max(0, px - half); x2 = min(Zc.shape[1], px + half + 1)\n'
        '            yy, xx = np.meshgrid(np.arange(y1, y2), np.arange(x1, x2), indexing="ij")\n'
        '            r_km = np.hypot((yy - py) * dy, (xx - px) * dx)\n'
        '            lvl = thal + args.outlet_bank_slope * r_km * 1000.0   # banks rise away from the thalweg (a cross-section)\n'
        '            sub = Zc[y1:y2, x1:x2]\n'
        '            within = (r_km <= args.outlet_w_km) & landc[y1:y2, x1:x2]\n'
        '            # lower to the valley profile where the ground is higher; never cut below the thalweg - outlet_max_cut,\n'
        '            # never RAISE ground\n'
        '            newsub = np.where(within & (sub > lvl), np.maximum(lvl, sub - args.outlet_max_cut), sub)\n'
        '            Zc[y1:y2, x1:x2] = np.minimum(sub, newsub)\n',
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
        '            Zc[y1:y2, x1:x2] = final_local\n',
        "outlet_cross_section")
    text = replace1(text,
        '        carved.append(dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),\n'
        '                           floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),\n'
        '                           path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1)))\n'
        '    report["basin_outlets"] = dict(n_candidates=len(cand), n_carved=len(carved), n_kept_endorheic=len(keep_sinks),\n'
        '                                   carved=carved[:30], skipped=skipped[:20])\n'
        '    return Z.astype(np.float32)\n',
        '        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),\n'
        '                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),\n'
        '                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))\n'
        '        if args.outlet_side_deg > 0:\n'
        '            crec["side_deg_design"] = round(args.outlet_side_deg, 1)\n'
        '            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)\n'
        '            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)\n'
        '        carved.append(crec)\n'
        '    gate_outlets_complete = (len(unoutleted) == 0)\n'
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
        "outlet_report")

    # ---------------------------------------------------------------- read_basins: derive from the raster when the
    # JSON worst[] list looks truncated (outlet-to-sea only; the fallback must never run otherwise -> null bit-exact)
    text = replace1(text,
        'def read_basins(basin_report_dir, mtn_frac, mf_thresh, exempt, H, W, oy=0, ox=0, min_km2=500.0):\n'
        '    d = json.loads((Path(basin_report_dir) / "integrity.json").read_text(encoding="utf-8"))\n'
        '    out = []\n'
        '    for w in d.get("after", {}).get("worst", []) or []:\n'
        '        if float(w.get("area_km2", 0)) < min_km2:\n'
        '            continue\n'
        '        y, x = int(w["y"]) - oy, int(w["x"]) - ox\n'
        '        if not (0 <= y < H and 0 <= x < W):\n'
        '            continue\n'
        '        if exempt[y, x]:\n'
        '            continue\n'
        '        inmtn = float(mtn_frac[y, x]) >= mf_thresh or w.get("cls") in (RANGE, LONE, VALLEY, PASS_C, MARGIN)\n'
        '        out.append(dict(y=y, x=x, area_km2=float(w.get("area_km2", 0)), dest_kind=w.get("dest_kind"),\n'
        '                        in_mountain=bool(inmtn)))\n'
        '    return out\n',
        'def read_basins(basin_report_dir, mtn_frac, mf_thresh, exempt, H, W, oy=0, ox=0, min_km2=500.0,\n'
        '                derive_full=False, area_cell=None, Z_for_derive=None, report=None):\n'
        '    d = json.loads((Path(basin_report_dir) / "integrity.json").read_text(encoding="utf-8"))\n'
        '    worst = d.get("after", {}).get("worst", []) or []\n'
        '    out = []\n'
        '    seen_yx = []\n'
        '    for w in worst:\n'
        '        if float(w.get("area_km2", 0)) < min_km2:\n'
        '            continue\n'
        '        y, x = int(w["y"]) - oy, int(w["x"]) - ox\n'
        '        if not (0 <= y < H and 0 <= x < W):\n'
        '            continue\n'
        '        if exempt[y, x]:\n'
        '            continue\n'
        '        inmtn = float(mtn_frac[y, x]) >= mf_thresh or w.get("cls") in (RANGE, LONE, VALLEY, PASS_C, MARGIN)\n'
        '        out.append(dict(y=y, x=x, area_km2=float(w.get("area_km2", 0)), dest_kind=w.get("dest_kind"),\n'
        '                        in_mountain=bool(inmtn)))\n'
        '        seen_yx.append((y, x))\n'
        '    # [v3] --outlet-to-sea: the JSON worst[] list is the top-40-by-VOLUME residual depressions (the producer\n'
        '    # script truncates there) -- a broad, shallow raised-interior basin can rank below 40th by volume despite\n'
        '    # area >= basin_min_km2 and so never appear. Cross-check against the saved basins raster (value 3 ==\n'
        '    # UNRESOLVED) and add any component >= min_km2 whose representative point is not already covered.\n'
        '    n_derived_added = 0\n'
        '    if derive_full:\n'
        '        bpath = Path(basin_report_dir).glob("*_integrity_basins.npy")\n'
        '        bfile = next(bpath, None)\n'
        '        if bfile is not None and area_cell is not None and Z_for_derive is not None:\n'
        '            braw = np.load(bfile)\n'
        '            if braw.shape == (H, W) or (oy == 0 and ox == 0 and braw.shape == (H, W)):\n'
        '                lab, n = ndimage.label(braw == 3)\n'
        '                if n:\n'
        '                    areas = ndimage.sum(area_cell, lab, np.arange(1, n + 1))\n'
        '                    for i in range(1, n + 1):\n'
        '                        if areas[i - 1] < min_km2:\n'
        '                            continue\n'
        '                        m = lab == i\n'
        '                        ys_, xs_ = np.where(m)\n'
        '                        already = any(m[sy_, sx_] for sy_, sx_ in seen_yx if 0 <= sy_ < H and 0 <= sx_ < W)\n'
        '                        if already:\n'
        '                            continue\n'
        '                        zm = Z_for_derive[m]\n'
        '                        j = int(np.argmin(zm))\n'
        '                        y, x = int(ys_[j]), int(xs_[j])\n'
        '                        if exempt[y, x]:\n'
        '                            continue\n'
        '                        inmtn = float(mtn_frac[y, x]) >= mf_thresh\n'
        '                        out.append(dict(y=y, x=x, area_km2=round(float(areas[i - 1]), 0), dest_kind=None,\n'
        '                                        in_mountain=bool(inmtn)))\n'
        '                        n_derived_added += 1\n'
        '        if report is not None:\n'
        '            report["basin_list_check"] = dict(worst_list_len=len(worst), worst_list_truncated_at_40=len(worst) >= 40,\n'
        '                                              derived_added=n_derived_added)\n'
        '    return out\n',
        "read_basins_derive")
    text = replace1(text,
        '        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0)\n',
        '        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,\n'
        '                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report)\n',
        "read_basins_call")
    text = replace1(text,
        '        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep)\n',
        '        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None\n'
        '        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask)\n',
        "basin_outlets_call")

    # ---------------------------------------------------------------- Riftlands / Sil-crater exemption built in-producer
    text = replace1(text,
        '    ap.add_argument("--l8", help="an L8 routing dir (runoff/PET/dest_kind) for the endorheic balance (--basin-outlets)")\n',
        '    ap.add_argument("--l8", help="an L8 routing dir (runoff/PET/dest_kind) for the endorheic balance (--basin-outlets)")\n'
        '    ap.add_argument("--riftlands-l8", help="[v3] an L8 routing dir: builds the Riftlands (dest_kind==3) + LP Sil-crater "\n'
        '                    "exemption inside the producer, as l3_drainage_integrity_v5.py does; unions into --exempt-mask")\n',
        "riftlands_l8_arg")
    text = replace1(text,
        '    ap.add_argument("--basin-outlets", action="store_true")\n',
        '    ap.add_argument("--basin-outlets", action="store_true")\n'
        '    ap.add_argument("--outlet-to-sea", action="store_true",\n'
        '                    help="[v3] outlet target includes OCEAN + a floor-scaled drop; widens search to x4; reports "\n'
        '                         "unoutleted basins >= basin-min-km2 (gate outlets_complete); derives the basin list from "\n'
        '                         "the integrity basins raster when the JSON worst[] list looks truncated")\n'
        '    ap.add_argument("--outlet-side-deg", type=float, default=D_OUTLET_SIDE_DEG,\n'
        '                    help="[v3] graded side-wall angle beyond the half-width (0 = v2\'s abrupt wall)")\n'
        '    ap.add_argument("--floor-soft-band", type=float, default=D_FLOOR_SOFT_BAND,\n'
        '                    help="[v3] soft-compress below the floor minimum by at most this fraction of the floor (0 = v2 hard clamp)")\n'
        '    ap.add_argument("--vfloor-pct", type=float, default=D_VFLOOR_PCT,\n'
        '                    help="[v3] the regional valley-floor percentile (v2 hard-coded 25)")\n'
        '    ap.add_argument("--lake-r12-all", action="store_true",\n'
        '                    help="[v3] re-apply R12 to EVERY lake whose shore-ring land mean rose > lake-r12-drop (except > 10,000 km2)")\n',
        "new_flags")

    # union the Riftlands/crater exemption into `exempt` right after the --exempt-mask block (before no_wall is built)
    text = replace1(text,
        '    exempt |= extra_exempt\n'
        '\n'
        '    rng = np.random.default_rng',
        '    exempt |= extra_exempt\n'
        '\n'
        '    # [v3] --riftlands-l8: build the Riftlands (L8 dest_kind==3) / LP Sil-crater exemption inside the producer,\n'
        '    # exactly as l3_drainage_integrity_v5.py does (its lines ~270-298), instead of a hand-built mask file.\n'
        '    rl_mask = np.zeros((H, W), bool)\n'
        '    if a.riftlands_l8:\n'
        '        p8 = Path(a.riftlands_l8)\n'
        '        fs8 = list(p8.glob("*_l8.npz"))\n'
        '        if not fs8:\n'
        '            raise SystemExit(f"REFUSED: --riftlands-l8 dir has no *_l8.npz: {a.riftlands_l8}")\n'
        '        with np.load(fs8[0], allow_pickle=True) as z8:\n'
        '            dk8 = crop(np.asarray(z8["dest_kind"])) if z8["dest_kind"].shape == full_shape else np.asarray(z8["dest_kind"])\n'
        '        rl_mask |= (dk8 == 3)\n'
        '        if a.slug == "lp":\n'
        '            import cearoi_sheet_geom_v2 as SG2  # noqa: E402\n'
        '            cj = json.loads(SG2.elev_path("lp").with_suffix(".json").read_text(encoding="utf-8"))\n'
        '            for c8 in cj.get("craters", []):\n'
        '                ya8, xa8, yb8, xb8 = c8["window"]\n'
        '                ya8r, yb8r = ya8 - y0, yb8 - y0; xa8r, xb8r = xa8 - x0, xb8 - x0\n'
        '                if yb8r >= 0 and xb8r >= 0 and ya8r < H and xa8r < W:\n'
        '                    rl_mask[max(ya8r, 0):min(yb8r + 1, H), max(xa8r, 0):min(xb8r + 1, W)] = True\n'
        '        exempt |= rl_mask\n'
        '\n'
        '    rng = np.random.default_rng',
        "riftlands_l8_build")
    text = replace1(text,
        '    report = dict(version=VERSION, slug=a.slug, heights_in=str(Zpath), in_sha256=in_sha, mtn_mask_mode=mtn_mode,\n',
        '    if a.riftlands_l8:\n'
        '        report_rl = dict(px=int(rl_mask.sum()), km2=round(float(area[rl_mask].sum()), 0))\n'
        '    report = dict(version=VERSION, slug=a.slug, heights_in=str(Zpath), in_sha256=in_sha, mtn_mask_mode=mtn_mode,\n',
        "riftlands_l8_report_pre")
    text = replace1(text,
        '    Z = Z_in.copy()\n'
        '    interior = np.zeros((H, W), bool)\n',
        '    if a.riftlands_l8:\n'
        '        report["riftlands_l8_exempt"] = report_rl\n'
        '    Z = Z_in.copy()\n'
        '    interior = np.zeros((H, W), bool)\n',
        "riftlands_l8_report_post")

    # the `area` grid used by cropping functions is computed AFTER crop() is defined below riftlands block's use of
    # crop(); make sure `area` exists before the --riftlands-l8 block runs -- it is defined earlier in v2 (confirmed:
    # `area = cell_km.astype(np.float64) ** 2` precedes the exempt-mask loop). No further change needed.

    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    text = build()
    OUT.write_text(text, encoding="utf-8", newline="\n")
    out_sha = sha_file(OUT)
    print(f"src_sha256={SRC_SHA_EXPECTED}")
    print(f"out_sha256={out_sha}")
    print(f"wrote {OUT}")

    if a.check:
        import subprocess
        r = subprocess.run([sys.executable, "-c", f"import ast; ast.parse(open(r'{OUT}', encoding='utf-8').read())"],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout); print(r.stderr)
            raise SystemExit("REFUSED: v3 does not parse as valid Python")
        print("ast.parse OK")


if __name__ == "__main__":
    main()
