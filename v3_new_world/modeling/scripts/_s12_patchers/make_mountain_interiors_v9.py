r"""make_mountain_interiors_v9.py (Builder I9, 2026-10-03) -- builds l3_mountain_interiors_v9.py from the
INSTALLED l3_mountain_interiors_v8.py (sha256 8bfc84f3551b89483d0b64a935f2aabaa8c5d9806a1d91d9d4ff5e416cfebaa0),
modelled on builder_I8's make_mountain_interiors_v8.py.

v9 = v8 + two precise fixes (the integrator's defects 1 and 2, on builder_I8's outputs):
  1. --outlet-mode spill (+ --outlet-max-notch-m N): v8's basin_outlets() always carves a LINEAR thalweg from
     the basin floor to the far target, so a low basin behind a high rim gets a nearly flat trench cut through
     whole ranges (ET: 20/49 outlets > 1,500 m cut, 7 > 2,500 m, max 4,676 m, paths to 1,121 km; LP: 15/35 >
     1,500 m, paths to 2,187 km). 'spill' instead: (a) finds S, the path's own barrier height (the single
     highest ORIGINAL point along the path -- the col); (b) sets the notch level L = max(floor, S - N); (c)
     FILLS the basin's depression below L (flood-filled from the sink, never crossing water/exempt cells) up
     to L minus a gentle 0.3 m/km drainage gradient toward the col (a maximum: it only raises, texture above
     the fill survives); (d) carves only a shallow NOTCH through the col with the existing cross-section,
     thalweg FLAT at L from the sink through the col (the basin side is already near L from the fill) and,
     downstream of the col, the LOWER of a 2 m/km pace line from L and the terrain's own net drop from the
     col subtracted from L (bounds the cut to at most S-L plus any local rise above the pace line, even on a
     winding multi-hundred-km path -- a naive per-segment ratchet was tried first and is NOT used, see the
     build report); stopping the first cell past the col where the natural terrain is already below the
     thalweg (natural drainage takes over). Off (mode=linear, the default) => bit-exact to v8.
  2. --pass-flank-min F: v8's pass_plains() lifts every drawn pass corridor unconditionally, so a corridor with
     LOW land on both sides (both ends opening to lowland, R117-7's "col between high ridges" not met) still
     gets raised into a welt (ET row 3577: 430-930 m lowland either side raised to ~2,000 m). F is the share of
     the corridor's 1-cell outer LAND boundary that must be RANGE/LONE (cls 4/5; MARGIN 11 does not count) for
     the corridor to get the pass-plain lift at all; below F it is left untouched (the interior rules apply to
     it like any other land). 0 (the default) => bit-exact to v8 (every corridor lifted, as before).
Both new flags default to the v8-equivalent (outlet-mode=linear, pass-flank-min=0) => v9 is bit-exact to v8.

Usage: python make_mountain_interiors_v9.py [--check]
"""
import hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_interiors_v8.py")
OUT = HERE / "l3_mountain_interiors_v9.py"
SRC_SHA = "8bfc84f3551b89483d0b64a935f2aabaa8c5d9806a1d91d9d4ff5e416cfebaa0"

REPL = [
    # ---- 1. docstring header ----------------------------------------------------------------------------------
    (r'''r"""l3_mountain_interiors_v8.py (Builder I8, 2026-10-03) -- v7 + two precise fixes (integrator review of''',
     r'''r"""l3_mountain_interiors_v9.py (Builder I9, 2026-10-03) -- v8 + two precise fixes (the integrator's
defects 1 and 2, on builder_I8's outputs):
  1. --outlet-mode spill (+ --outlet-max-notch-m N, runbook value 500): v8's basin_outlets() always carves a
     LINEAR thalweg from the basin floor to the far target, so a low basin behind a high rim gets a nearly
     flat trench cut through whole ranges (ET: 20/49 outlets > 1,500 m cut, 7 > 2,500 m, max 4,676 m, paths to
     1,121 km; LP: 15/35 > 1,500 m, paths to 2,187 km). 'spill' instead: (a) S = the path's own barrier height
     (the maximum ORIGINAL height along it, up to the first cell below the floor -- the col); (b) the notch
     level L = max(floor, S - N); (c) FILLS the basin's depression below L (flood-filled from the sink, never
     crossing water/exempt cells) up to L minus a gentle 0.3 m/km drainage gradient toward the col (a MAXIMUM:
     it only raises a cell, texture above the fill survives); (d) carves only a shallow NOTCH through the col
     with the existing cross-section (the floor half-width, --outlet-side-deg, the slope limit), thalweg FLAT
     at L from the sink through the col (the basin side is already near L from the fill) and descending
     downstream of the col at max(2 m/km, the natural terrain's own per-segment descent), stopping at the
     first path cell past the col where the natural (uncarved) terrain is already below the thalweg (natural
     drainage takes over from there). mode=linear (the default) => bit-exact to v8.
  2. --pass-flank-min F: v8's pass_plains() lifts every drawn pass corridor unconditionally, so a corridor
     with LOW land on BOTH sides (opening to lowland at both ends, not R117-7's "col between high ridges") can
     still be raised into a welt (ET row 3577: 430-930 m lowland either side raised to ~2,000 m). F is the
     share of the corridor's 1-cell outer LAND boundary that must be RANGE/LONE (cls 4/5; MARGIN 11 does not
     count) for the corridor to get the pass-plain lift at all; below F it is left untouched (the interior
     rules apply to it like any other land). 0 (the default) => bit-exact to v8 (every corridor lifted).
Both new flags default to the v8-equivalent (outlet-mode=linear, pass-flank-min=0) => v9 is bit-exact to v8.

l3_mountain_interiors_v8.py (Builder I8, 2026-10-03) -- v7 + two precise fixes (integrator review of'''),

    # ---- 2. VERSION --------------------------------------------------------------------------------------------
    (r'''VERSION = "l3_mountain_interiors_v8"''',
     r'''VERSION = "l3_mountain_interiors_v9"'''),

    # ---- 3. new constants ---------------------------------------------------------------------------------------
    (r'''D_PASS_OPEN_GRADE = 0.0                               # [v8] --pass-open-grade: cap a pass corridor's target ramp slope from an open lowland edge (0 = off)
SEED = 20260918''',
     r'''D_PASS_OPEN_GRADE = 0.0                               # [v8] --pass-open-grade: cap a pass corridor's target ramp slope from an open lowland edge (0 = off)
D_OUTLET_MAX_NOTCH_M = 500.0                          # [v9] --outlet-mode spill: cap the notch cut at S (the path's own barrier height) minus this many metres
D_PASS_FLANK_MIN = 0.0                                # [v9] --pass-flank-min: a pass corridor needs at least this RANGE/LONE share on its outer land boundary to get the pass-plain lift (0 = off)
SEED = 20260918'''),

    # ---- 4. argparse: --outlet-mode / --outlet-max-notch-m (next to --outlet-side-deg) ------------------------
    (r'''    ap.add_argument("--outlet-side-deg", type=float, default=D_OUTLET_SIDE_DEG,
                    help="[v3] graded side-wall angle beyond the half-width (0 = v2's abrupt wall)")''',
     r'''    ap.add_argument("--outlet-side-deg", type=float, default=D_OUTLET_SIDE_DEG,
                    help="[v3] graded side-wall angle beyond the half-width (0 = v2's abrupt wall)")
    ap.add_argument("--outlet-mode", choices=["linear", "spill"], default="linear",
                    help="[v9] 'linear' = v8's straight-line thalweg from the basin floor to the target "
                         "(unchanged, the default). 'spill' = R117-9/R121-2: fill the basin to a notch level "
                         "L just below the path's own barrier height S (L = max(floor, S - "
                         "outlet-max-notch-m)) and carve only a shallow notch through the col, instead of a "
                         "deep linear gorge")
    ap.add_argument("--outlet-max-notch-m", type=float, default=D_OUTLET_MAX_NOTCH_M,
                    help="[v9] --outlet-mode spill: the notch is cut no deeper than (the path's own original "
                         "barrier height S) minus this many metres, floored at the basin's own floor")''',

     ),

    # ---- 5. argparse: --pass-flank-min (next to --pass-open-grade) --------------------------------------------
    (r'''    ap.add_argument("--pass-open-grade", type=float, default=D_PASS_OPEN_GRADE,
                    help="[v8] cap a pass corridor's target at Z_open_edge + this slope x 1000 x d_open_km, "
                         "where an 'open' edge cell is a corridor cell with a non-corridor non-mountain land "
                         "neighbour more than 150 m below the corridor's local target; grades the plain UP from "
                         "the lowland at this slope instead of stepping to the base fraction (0 = off, v7's "
                         "abrupt base step)")''',
     r'''    ap.add_argument("--pass-open-grade", type=float, default=D_PASS_OPEN_GRADE,
                    help="[v8] cap a pass corridor's target at Z_open_edge + this slope x 1000 x d_open_km, "
                         "where an 'open' edge cell is a corridor cell with a non-corridor non-mountain land "
                         "neighbour more than 150 m below the corridor's local target; grades the plain UP from "
                         "the lowland at this slope instead of stepping to the base fraction (0 = off, v7's "
                         "abrupt base step)")
    ap.add_argument("--pass-flank-min", type=float, default=D_PASS_FLANK_MIN,
                    help="[v9] a pass corridor's flank share = the fraction of its 1-cell outer LAND boundary "
                         "that is RANGE/LONE (MARGIN does not count); below this fraction the corridor gets "
                         "NO pass-plain lift at all (left to the interior rules like any other land) -- a "
                         "true pass has mountains along its SIDES, not just high ends (0 = off, v8's "
                         "unconditional lift)")'''),

    # ---- 6. _carve_path: accept an explicit per-cell thalweg override (every existing call site passes None) --
    (r'''    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_):
        """[v4] shared graded-valley carve (factored out of the per-basin loop so --outlet-fill-spill can
        reuse it): descends the thalweg monotonically from floor_ to tgt_z_ along path_, with graded banks
        / side walls exactly as the normal outlet carve."""''',
     r'''    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_, thal_override=None):
        """[v4] shared graded-valley carve (factored out of the per-basin loop so --outlet-fill-spill can
        reuse it): descends the thalweg monotonically from floor_ to tgt_z_ along path_, with graded banks
        / side walls exactly as the normal outlet carve. [v9] thal_override, if given, is a per-path-cell
        thalweg (same length as path_, physical units) used VERBATIM instead of the floor_->tgt_z_ linear
        interpolation -- --outlet-mode spill's own ratchet profile; every existing call site passes None
        (bit-exact to v8)."""'''),

    (r'''        for kk, (py, px) in enumerate(path_):
            thal = floor_ + (tgt_z_ - floor_) * (dists_[kk] / total_)''',
     r'''        for kk, (py, px) in enumerate(path_):
            thal = thal_override[kk] if thal_override is not None else \
                   floor_ + (tgt_z_ - floor_) * (dists_[kk] / total_)'''),

    # ---- 7. new nested helper _outlet_spill (after _carve_path, before _enforce_slope_corridor) -----------------
    (r'''            Zc_[y1:y2, x1:x2] = final_local
        return npath_, total_, max_r_cut_km_, max_side_deg_measured_, touched_

    def _enforce_slope_corridor(Zc_, touched_, landc_, deg_limit, max_iter=200):''',
     r'''            Zc_[y1:y2, x1:x2] = final_local
        return npath_, total_, max_r_cut_km_, max_side_deg_measured_, touched_

    def _outlet_spill(Zc_, Zorigc_, landc_, exemptc_, acellc_, path_, floor_):
        """[v9] --outlet-mode spill (R117-9 / R121-2): replaces the straight-line floor_->target thalweg with
        a FILL + NOTCH pair, so a low basin behind a high rim no longer gets a deep linear gorge cut through
        the whole range.
          (a) S = the maximum ORIGINAL (pre-carve) height along path_ (the col: the single highest path cell
              -- path_ is a minimax/lowest-barrier route, so this IS the true barrier height it must cross;
              the spec's "up to the first cell lower than the floor" is the common case, but a path that
              dips through an intermediate, even-lower saddle before the true high barrier needs the GLOBAL
              argmax, not the first sub-floor cell, or a later taller crossing gets mistaken for "downstream"
              of a false col and ratchet-carved far too deep -- found and fixed in this builder's own v9
              proof run, see the build report).
          (b) L = max(floor_, S - args.outlet_max_notch_m): the notch level.
          (c) FILL: the connected depression below L, flood-filled from the sink (8-connected, never crossing
              water, exempt cells, or the crop boundary), rises to L minus a gentle 0.3 m/km drainage gradient
              toward the col -- a MAXIMUM (it only raises a cell, never lowers one, so texture above the fill
              level survives).
          (d) NOTCH: carve path_'s existing cross-section (reusing _carve_path) with a thalweg that is FLAT at
              L from the sink through the col (the basin side is already filled near L by step c, so this
              leg is normally a no-op cut) and, ONLY DOWNSTREAM of the col, the LOWER of a straight 2 m/km
              pace line from L and the terrain's own NET drop from the col (orig_h[col] - orig_h[k])
              subtracted from L -- i.e. the terrain's own profile shifted down by the SAME (S - L) notch
              depth cut at the col, wherever that net drop is gentler than the pace line; this bounds the
              downstream cut to at most max(S - L, a local rise above the pace line) regardless of path
              length (a per-SEGMENT ratchet -- summing every downhill step with no credit for the matching
              uphill ones -- was tried first and blew up past 10,000 m on a winding multi-hundred-km ET
              outlet; this net-drop form does not, see the build report). Carving stops at the first path
              cell past the col whose natural (uncarved) height is already below the thalweg there (natural
              drainage takes over from that point).
        Returns (carve_stats, info): carve_stats is exactly what _carve_path returns (so --outlet-slope-limit
        / the caller's measurement code needs no change); info carries the new per-basin report fields."""
        npath_s = len(path_)
        orig_h = [float(Zorigc_[p]) for p in path_]
        k_col = int(np.argmax(orig_h))
        S = orig_h[k_col]
        L = max(floor_, S - args.outlet_max_notch_m)
        col_y, col_x = path_[k_col]
        # ---- (c) FILL: the connected depression below L, flooded from the sink, never crossing water/exempt --
        flood_src = (Zc_ < L) & landc_ & ~exemptc_
        lab_f, _n_f = ndimage.label(flood_src, structure=np.ones((3, 3), bool))
        sy0, sx0 = path_[0]
        sink_lab = int(lab_f[sy0, sx0])
        fill_area_km2 = fill_vol_km3 = max_raise_m = 0.0
        if sink_lab > 0:
            flood_mask = lab_f == sink_lab
            yy_, xx_ = np.meshgrid(np.arange(Zc_.shape[0]), np.arange(Zc_.shape[1]), indexing="ij")
            d_col_km = np.hypot((yy_ - col_y) * dy, (xx_ - col_x) * dx)
            fill_target = L - 0.3 * d_col_km
            raise_here = flood_mask & (fill_target > Zc_)
            if raise_here.any():
                delta = fill_target[raise_here] - Zc_[raise_here]
                fill_area_km2 = float(acellc_[raise_here].sum())
                fill_vol_km3 = float((delta / 1000.0 * acellc_[raise_here]).sum())
                max_raise_m = float(delta.max())
                Zc_[raise_here] = fill_target[raise_here]
        # ---- (d) NOTCH: flat at L through the col; downstream of the col the thalweg is the LOWER of (i) a
        # straight 2 m/km pace line from L and (ii) the natural terrain's own NET drop from the col (orig_h at
        # the col minus orig_h[k]) subtracted from L -- i.e. the terrain's own profile, shifted down by the
        # SAME (S - L) notch depth cut at the col, wherever that net drop is gentler than the pace line. This
        # keeps the cut depth bounded by max(S - L, local rise above the pace line) at every point -- a per-
        # SEGMENT ratchet (sum every downhill step, never crediting an uphill one) was tried first and blew up
        # on a winding path with repeated dip/rise terrain (summed EVERY local drop with no credit for the
        # matching rises, 10,000+ m on ET's longest outlets); this net-drop-from-the-col form is bounded by
        # construction and was verified not to regress v8's worst case (see the build report).
        dists_s = [0.0]
        for k in range(1, npath_s):
            py, px = path_[k]; qy, qx = path_[k - 1]
            dists_s.append(dists_s[-1] + float(np.hypot((py - qy) * dy, (px - qx) * dx)))
        thal_s = [L] * npath_s
        for k in range(k_col + 1, npath_s):
            dist_km = dists_s[k] - dists_s[k_col]
            pace_line = L - 2.0 * dist_km
            natural_shifted = orig_h[k] - (S - L)
            thal_s[k] = min(pace_line, natural_shifted)
        stop_k = npath_s
        for k in range(k_col + 1, npath_s):
            if orig_h[k] < thal_s[k]:
                stop_k = k
                break
        carve_path = path_[:stop_k]
        thal_use = thal_s[:stop_k]
        notch_depth_m = max([orig_h[k] - thal_s[k] for k in range(k_col + 1)] + [0.0])
        carved_km = dists_s[stop_k - 1] if stop_k > 0 else 0.0
        tgt_ref = thal_use[-1] if thal_use else L
        carve_stats = _carve_path(Zc_, landc_, carve_path, L, tgt_ref, thal_override=thal_use)
        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],
                   fill_area_km2=round(fill_area_km2, 0), fill_volume_km3=round(fill_vol_km3, 4),
                   fill_max_raise_m=round(max_raise_m, 1), notch_depth_m=round(notch_depth_m, 1),
                   carved_path_km=round(carved_km, 1), carve_path_cells=int(stop_k),
                   notch_end_m=round(tgt_ref, 1))
        return carve_stats, info

    def _enforce_slope_corridor(Zc_, touched_, landc_, deg_limit, max_iter=200):'''),

    # ---- 8. basin_outlets() signature: accept exempt (for the spill flood's "never crossing" rule) -------------
    (r'''def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,
                  basins_raster=None, lake_id=None, interior=None):''',
     r'''def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,
                  basins_raster=None, lake_id=None, interior=None, exempt=None):'''),

    # ---- 9. the per-basin carve call: branch on --outlet-mode ---------------------------------------------------
    (r'''        if args.outlet_path_smooth > 0:
            path, smooth_rec = smooth_outlet_path(path, med_km, dy, dx, args.outlet_path_smooth, landc)
        else:
            smooth_rec = None
        tgt_z = float(Zc[path[-1]])
        npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)
        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())''',
     r'''        if args.outlet_path_smooth > 0:
            path, smooth_rec = smooth_outlet_path(path, med_km, dy, dx, args.outlet_path_smooth, landc)
        else:
            smooth_rec = None
        spill_info = None
        if args.outlet_mode == "spill":
            exemptc = exempt[ya:yb, xa:xb] if exempt is not None else np.zeros(Zc.shape, bool)
            (npath, total, max_r_cut_km, max_side_deg_measured, touched), spill_info = _outlet_spill(
                Zc, Z_in[ya:yb, xa:xb], landc, exemptc, a_cell[ya:yb, xa:xb], path, floor)
            tgt_z = spill_info["notch_end_m"]
        else:
            tgt_z = float(Zc[path[-1]])
            npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)
        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())'''),

    # ---- 10. merge the spill info into the per-basin record ---------------------------------------------------
    (r'''        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),
                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),
                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))
        if args.outlet_side_deg > 0:''',
     r'''        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),
                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),
                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))
        if spill_info is not None:
            crec.update(spill_info)
        if args.outlet_side_deg > 0:'''),

    # ---- 11. sheet-wide spill summary + gate, before the function returns ---------------------------------------
    (r'''    if args.interior_hill_texture > 0:
        defd = [c.get("texture_defade_cells", 0) for c in carved] + [f.get("texture_defade_cells", 0) for f in filled]
        defm = [c.get("texture_defade_max_change_m", 0.0) for c in carved] + \
               [f.get("texture_defade_max_change_m", 0.0) for f in filled]
        report["basin_outlets"]["texture_defade"] = dict(
            defade_km=D_TEXTURE_DEFADE_KM, total_cells=int(sum(defd)),
            max_change_m=round(max(defm), 2) if defm else 0.0)
    return Z.astype(np.float32)''',
     r'''    if args.interior_hill_texture > 0:
        defd = [c.get("texture_defade_cells", 0) for c in carved] + [f.get("texture_defade_cells", 0) for f in filled]
        defm = [c.get("texture_defade_max_change_m", 0.0) for c in carved] + \
               [f.get("texture_defade_max_change_m", 0.0) for f in filled]
        report["basin_outlets"]["texture_defade"] = dict(
            defade_km=D_TEXTURE_DEFADE_KM, total_cells=int(sum(defd)),
            max_change_m=round(max(defm), 2) if defm else 0.0)
    if args.outlet_mode == "spill":
        # [v9] the sheet-wide spill/notch summary + its own gate (notch depth <= outlet_max_notch_m + 50 m)
        notch_depths = [c.get("notch_depth_m", 0.0) for c in carved]
        carved_kms = [c.get("carved_path_km", 0.0) for c in carved]
        report["basin_outlets"]["spill"] = dict(
            outlet_max_notch_m=args.outlet_max_notch_m, n_outlets=len(carved),
            max_notch_depth_m=round(max(notch_depths), 1) if notch_depths else 0.0,
            notch_gate_ok=bool(not notch_depths or max(notch_depths) <= args.outlet_max_notch_m + 50.0),
            max_carved_path_km=round(max(carved_kms), 1) if carved_kms else 0.0,
            total_fill_area_km2=round(sum(c.get("fill_area_km2", 0.0) for c in carved), 0),
            total_fill_volume_km3=round(sum(c.get("fill_volume_km3", 0.0) for c in carved), 4))
    return Z.astype(np.float32)'''),

    # ---- 12. pass_plains(): the flank-share gate (before the rim/target computation) ----------------------------
    (r'''        mloc = (lab[ya:yb, xa:xb] == i)
        Zl = out[ya:yb, xa:xb]; mtnl = mtn[ya:yb, xa:xb]; al = a_cell[ya:yb, xa:xb]
        if al[mloc].sum() < 50:
            continue
        rim = ndimage.binary_dilation(mloc, iterations=rim_px) & mtnl''',
     r'''        mloc = (lab[ya:yb, xa:xb] == i)
        Zl = out[ya:yb, xa:xb]; mtnl = mtn[ya:yb, xa:xb]; al = a_cell[ya:yb, xa:xb]
        if al[mloc].sum() < 50:
            continue
        flank_share = None
        if args.pass_flank_min > 0:
            # [v9] R117-7: a true pass has mountains along its SIDES, not just high ends -- a corridor whose
            # outer 1-cell LAND boundary is mostly NOT range/lone (low land at both sides, high only at the
            # ends) gets NO pass-plain lift; it is left to the interior rules like any other land.
            landl0 = land[ya:yb, xa:xb]; clsl0 = cls[ya:yb, xa:xb]
            boundary = ndimage.binary_dilation(mloc, iterations=1) & ~mloc & landl0
            flank_land_n = int(boundary.sum())
            flank_mtn_n = int((boundary & np.isin(clsl0, [RANGE, LONE])).sum())
            flank_share = round(flank_mtn_n / flank_land_n, 3) if flank_land_n > 0 else 0.0
            if flank_share < args.pass_flank_min:
                recs.append(dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), flank_share=flank_share,
                                 lifted=False))
                continue
        rim = ndimage.binary_dilation(mloc, iterations=rim_px) & mtnl'''),

    # ---- 13. pass_plains(): record flank_share / lifted=True on every lifted corridor ----------------------------
    (r'''        rec = dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), ridge_mean_m=round(ridge, 1),
                  base_m=round(base, 1), saddle_m=round(saddle, 1),
                  now_p10=round(float(np.percentile(Zl[mloc], 10)), 1),
                  now_max=round(float(Zl[mloc].max()), 1))
        if open_rec is not None:
            rec.update(open_rec)
        recs.append(rec)''',
     r'''        rec = dict(id=int(i), area_km2=round(float(al[mloc].sum()), 0), ridge_mean_m=round(ridge, 1),
                  base_m=round(base, 1), saddle_m=round(saddle, 1),
                  now_p10=round(float(np.percentile(Zl[mloc], 10)), 1),
                  now_max=round(float(Zl[mloc].max()), 1))
        if open_rec is not None:
            rec.update(open_rec)
        if flank_share is not None:
            rec["flank_share"] = flank_share
            rec["lifted"] = True
        recs.append(rec)'''),

    # ---- 14. pass_plains(): the flank-blocked summary in the report -------------------------------------------
    (r'''    recs.sort(key=lambda d: -d["area_km2"])
    report["passes"] = dict(n=len(recs), listed=recs[:40])
    return out.astype(np.float32), touched''',
     r'''    recs.sort(key=lambda d: -d["area_km2"])
    report["passes"] = dict(n=len(recs), listed=recs[:40])
    if args.pass_flank_min > 0:
        report["passes"]["flank_min"] = args.pass_flank_min
        report["passes"]["n_flank_blocked"] = int(sum(1 for r in recs if r.get("lifted") is False))
        report["passes"]["km2_flank_blocked"] = round(
            sum(r["area_km2"] for r in recs if r.get("lifted") is False), 0)
    return out.astype(np.float32), touched'''),

    # ---- 15. main(): pass exempt into basin_outlets() -----------------------------------------------------------
    (r'''        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,
                          basins_raster=basins_raster, lake_id=lake_id, interior=interior_bo)''',
     r'''        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,
                          basins_raster=basins_raster, lake_id=lake_id, interior=interior_bo, exempt=exempt)'''),

    # ---- 16. main(): record the two new flags in the report's params -------------------------------------------
    (r'''                  params={k: getattr(a, k) for k in ("mf_thresh", "mf_radius_km", "floor_lo", "floor_hi", "ridge_lo",
                          "ridge_hi", "ridge_pct", "ridge_dilate_km", "blend_km", "basin_min_km2", "outlet_w_km",
                          "keep_endorheic", "lake_r12_drop")})''',
     r'''                  params={k: getattr(a, k) for k in ("mf_thresh", "mf_radius_km", "floor_lo", "floor_hi", "ridge_lo",
                          "ridge_hi", "ridge_pct", "ridge_dilate_km", "blend_km", "basin_min_km2", "outlet_w_km",
                          "keep_endorheic", "lake_r12_drop", "outlet_mode", "outlet_max_notch_m",
                          "pass_flank_min")})'''),
]


def main():
    raw = SRC.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for i, (old, new) in enumerate(REPL):
        n = t.count(old)
        if n != 1:
            raise SystemExit(f"ANCHOR #{i} matched {n} times: {old[:70]!r}")
        t = t.replace(old, new, 1)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    if "--check" in sys.argv:
        cur = OUT.read_bytes() if OUT.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if OUT.exists():
        raise SystemExit(f"REFUSED: {OUT} exists")
    OUT.write_bytes(out)
    print("src", sha, "out", osha)


if __name__ == "__main__":
    main()
