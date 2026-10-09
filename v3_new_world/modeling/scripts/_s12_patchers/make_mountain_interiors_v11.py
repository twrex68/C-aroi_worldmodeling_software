r"""make_mountain_interiors_v11.py (Builder I11, 2026-10-03) -- builds l3_mountain_interiors_v11.py from the
BUILDER I10 v10 (<SCR>\builder_I10\l3_mountain_interiors_v10.py, sha256 0a07cfa2d2e4a35e...).

v11 = v10 + two precise fixes (the integrator's defects 1 and 2, on <SCR>\runner_I10\plates\et_interiors_v10.png):
  1. --outlet-fill-basin-mask (REVISED per the integrator's 2026-10-03 stop/rework: a first version that grew a
     window around the sink, doubling until the flood stopped touching the window edge or the full sheet, was
     found on real ET data to blow up -- 6 of 57 outlets' floods never stop touching short of the full sheet,
     because many "basins" are the deepest part of a much larger depression enclosed by the barrier S; below
     L, the flood connects across the continent's lowlands (one basin's fill reached 10,502,744 km2 against
     v10's own 287,778 km2 for the SAME basin). The bounded rule: the FILL region = the connected component of
     the INTEGRITY BASINS RASTER (<basin-report dir>\<slug>_integrity_basins.npy, read ONCE on the full sheet)
     that contains the sink, intersected with (Z < L) -- never the raw below-L flood. Value 2 (sanctioned) and
     value 3 (unresolved) are labelled SEPARATELY, 8-connected, exactly as read_basins()/the v6 derive do --
     never merged. If the sink is not inside any such component, falls back to v10's crop-clipped flood (and
     is counted, per basin and sheet-wide). The fill is applied on a window covering the component's bounding
     box + 2 cells; the NOTCH carve keeps using the original crop, unchanged. Per basin: the component's area,
     the fill area (<= the component's area by construction), whether the component exceeded the old crop,
     and the fallback flag. Off (default) = v10's crop-clipped fill, bit-exact.
  2. --fill-texture AMP_M (UNCHANGED from the stopped build): v10's FILL sets every flooded cell to L minus a
     0.3 m/km gradient -- a flat plain (panel c5). Adds the SAME band-limited (4-20 km DoG) isotropic noise
     pass A's --interior-hill-texture uses, seed salted PER BASIN (its own sink yx); targets local 5 km std =
     AMP/2; fades to 0 over 10 km at the fill edge and within 5 km of the carved thalweg; never above L+AMP,
     never into a pit > AMP/2 below the 10 km neighbourhood mean. Off (default, AMP<=0) = v10's flat gradient
     fill, bit-exact.
Both flags default OFF => v11 is bit-exact to v10.

Usage: python make_mountain_interiors_v11.py --src <SCR>\builder_I10\l3_mountain_interiors_v10.py
       --out <SCR>\builder_I11\l3_mountain_interiors_v11.py [--check]
"""
import argparse, hashlib, sys
from pathlib import Path

SRC_SHA = "0a07cfa2d2e4a35e99021bc3421da72ca45c352c3f2a54b21bd169b95d8c0864"

REPL = [
    # 1. header docstring
    ('r"""l3_mountain_interiors_v10.py (the integrator, 2026-10-03) -- v9 + --outlet-mode floorfill (audit F116): the basin',
     'r"""l3_mountain_interiors_v11.py (Builder I11, 2026-10-03) -- v10 + two precise fixes (the integrator\'s defects 1\n'
     'and 2, on the et_interiors_v10.png plate):\n'
     '  1. --outlet-fill-basin-mask: v10\'s --outlet-mode floorfill/valley FILL (in _outlet_spill) flooded the basin\n'
     '     below L only inside the outlet\'s own --outlet-margin-km crop window, so a basin bigger than the crop was\n'
     '     cut off at the window edge -- a straight boundary between two fill levels (ET\'s deepest-outlet basin,\n'
     '     report_yx 6179,3719, panel c4). The FILL region is the connected component of the INTEGRITY BASINS\n'
     '     RASTER that contains the sink, intersected with (Z < L) -- never the raw below-L flood, which was found\n'
     '     (on real ET data, during this build) to cross into the surrounding lowlands past any one basin when a\n'
     '     window-growing approach was tried first. Value 2 (sanctioned) and value 3 (unresolved) are labelled\n'
     '     SEPARATELY, 8-connected, exactly as read_basins() does -- never merged. Falls back to v10\'s crop-\n'
     '     clipped flood (counted) if the sink is not inside any component. The NOTCH carve keeps using the\n'
     '     original crop, unchanged. Per basin: the component\'s area, the fill area (<= the component\'s area),\n'
     '     whether the component exceeded the old crop, and the fallback flag. Off (default) = v10\'s crop-\n'
     '     clipped fill, bit-exact.\n'
     '  2. --fill-texture AMP_M: v10\'s FILL sets every flooded cell to L minus a 0.3 m/km gradient -- a flat plain\n'
     '     that wipes the pass-A hill texture (panel c5: a flat ~2,900 m plateau ~300 km long), against R121-2\'s\n'
     '     "raised plains with some hill character". After each basin\'s own fill, adds the SAME band-limited\n'
     '     (4-20 km DoG) isotropic noise pass A\'s --interior-hill-texture uses, with the seed salted PER BASIN\n'
     '     (its own sink yx) instead of per-sheet; targets a local 5 km std of AMP/2 on the filled cells; fades to\n'
     '     0 over 10 km at the fill\'s own edge and within 5 km of this basin\'s own carved thalweg; never raises a\n'
     '     filled cell above L + AMP, and never lowers one into a pit more than AMP/2 below its 10 km neighbourhood\n'
     '     mean. Off (default, AMP<=0) = v10\'s flat gradient fill, bit-exact.\n'
     'Both flags default OFF => v11 is bit-exact to v10.\n\n'
     'l3_mountain_interiors_v10.py (the integrator, 2026-10-03) -- v9 + --outlet-mode floorfill (audit F116): the basin', 1),
    ('VERSION = "l3_mountain_interiors_v10"', 'VERSION = "l3_mountain_interiors_v11"', 1),
    # 2. new default constant
    ('D_PASS_FLANK_MIN = 0.0                                # [v9] --pass-flank-min: a pass corridor needs at least this RANGE/LONE share on its outer land boundary to get the pass-plain lift (0 = off)\nSEED = 20260918\n',
     'D_PASS_FLANK_MIN = 0.0                                # [v9] --pass-flank-min: a pass corridor needs at least this RANGE/LONE share on its outer land boundary to get the pass-plain lift (0 = off)\n'
     'D_FILL_TEXTURE_M = 0.0                                # [v11] --fill-texture: hill texture (4-20 km DoG) on each basin\'s FILLED cells, target 5 km std = AMP/2 (0 = off)\n'
     'SEED = 20260918\n', 1),
    # 3. one-time (per sheet, not per basin) labelling of the integrity basins raster's value-2 and value-3
    # components, separately, 8-connected -- read once before the per-basin loop
    ('''    carved = []; skipped = []; unoutleted = []; filled = []
    basin_lab_full = None
    if args.outlet_fill_spill and basins_raster is not None:
        # basins_raster: 1 Riftlands sub-basin, 2 endorheic basin (the INTEGRITY producer's OWN sanctioning,
        # a separate mechanism from our --keep-endorheic choice here), 3 unresolved -- any of the three is
        # a closed depression whose extent we must exclude from the fill-spill target search
        basin_lab_full, _n_basin_lab = ndimage.label(basins_raster > 0)

    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_, thal_override=None):
''',
     '''    carved = []; skipped = []; unoutleted = []; filled = []
    basin_lab_full = None
    if args.outlet_fill_spill and basins_raster is not None:
        # basins_raster: 1 Riftlands sub-basin, 2 endorheic basin (the INTEGRITY producer's OWN sanctioning,
        # a separate mechanism from our --keep-endorheic choice here), 3 unresolved -- any of the three is
        # a closed depression whose extent we must exclude from the fill-spill target search
        basin_lab_full, _n_basin_lab = ndimage.label(basins_raster > 0)
    # [v11] fix 1 (the integrator's bounded rule): the FILL stays INSIDE the integrity pass's own basin
    # component, never the raw below-L flood (which can cross into the surrounding lowlands past any one
    # basin -- found on real ET data when a window-growing approach was tried first). Value 2 (sanctioned)
    # and value 3 (unresolved) are labelled SEPARATELY, 8-connected, exactly as read_basins() does -- never
    # merged together. Read ONCE on the full sheet, before the per-basin loop.
    lab_v2_full = lab_v3_full = None
    slices_v2 = slices_v3 = None
    if args.outlet_fill_basin_mask and basins_raster is not None:
        lab_v2_full, _n_v2 = ndimage.label(basins_raster == 2, structure=np.ones((3, 3), bool))
        lab_v3_full, _n_v3 = ndimage.label(basins_raster == 3, structure=np.ones((3, 3), bool))
        slices_v2 = ndimage.find_objects(lab_v2_full)
        slices_v3 = ndimage.find_objects(lab_v3_full)

    def _carve_path(Zc_, landc_, path_, floor_, tgt_z_, thal_override=None):
''', 1),
    # 4. the FILL step: the fill stays inside the raster component containing the sink (fix 1, bounded)
    ('''        col_y, col_x = path_[k_col]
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
''',
     '''        col_y, col_x = path_[k_col]
        # ---- (c) FILL: the connected depression below L, flooded from the sink, never crossing water/exempt --
        flood_src = (Zc_ < L) & landc_ & ~exemptc_
        lab_f, _n_f = ndimage.label(flood_src, structure=np.ones((3, 3), bool))
        sy0, sx0 = path_[0]
        sink_lab = int(lab_f[sy0, sx0])
        fill_area_km2 = fill_vol_km3 = max_raise_m = 0.0
        basin_mask_component_area_km2 = 0.0
        basin_mask_exceeded_old_crop = False
        basin_mask_fallback = False
        raise_here = np.zeros(Zc_.shape, bool)
        Zw, landw, exemptw, acellw = Zc_, landc_, exemptc_, acellc_
        wya, wyb, wxa, wxb = ya, yb, xa, xb
        col_y_w, col_x_w = col_y, col_x
        if sink_lab > 0:
            flood_mask = lab_f == sink_lab
            use_mask_fill = False
            if (args.outlet_fill_basin_mask and args.outlet_mode in ("floorfill", "valley")
                    and lab_v2_full is not None):
                # [v11] fix 1: the fill stays INSIDE the integrity pass's own basin component (never the raw
                # below-L flood). Check value-2 then value-3 at the sink's full-sheet position (never merged).
                gy0_, gx0_ = int(sy0 + ya), int(sx0 + xa)
                comp_id = 0; lab_src = None; sl = None
                v2id = int(lab_v2_full[gy0_, gx0_])
                if v2id > 0:
                    comp_id, lab_src, sl = v2id, lab_v2_full, slices_v2[v2id - 1]
                else:
                    v3id = int(lab_v3_full[gy0_, gx0_])
                    if v3id > 0:
                        comp_id, lab_src, sl = v3id, lab_v3_full, slices_v3[v3id - 1]
                if comp_id > 0:
                    ysl, xsl = sl
                    bya = max(0, ysl.start - 2); byb = min(H, ysl.stop + 2)
                    bxa = max(0, xsl.start - 2); bxb = min(W, xsl.stop + 2)
                    comp_mask_w = lab_src[bya:byb, bxa:bxb] == comp_id
                    basin_mask_component_area_km2 = float(a_cell[bya:byb, bxa:bxb][comp_mask_w].sum())
                    basin_mask_exceeded_old_crop = bool(bya < ya or byb > yb or bxa < xa or bxb > xb)
                    wya, wyb, wxa, wxb = bya, byb, bxa, bxb
                    Zw = Z[wya:wyb, wxa:wxb]
                    landw = land[wya:wyb, wxa:wxb]
                    exemptw = exempt[wya:wyb, wxa:wxb] if exempt is not None else np.zeros(Zw.shape, bool)
                    acellw = a_cell[wya:wyb, wxa:wxb]
                    col_y_w, col_x_w = col_y + ya - wya, col_x + xa - wxa
                    flood_mask = comp_mask_w
                    use_mask_fill = True
                else:
                    basin_mask_fallback = True
            yy_, xx_ = np.meshgrid(np.arange(Zw.shape[0]), np.arange(Zw.shape[1]), indexing="ij")
            d_col_km = np.hypot((yy_ - col_y_w) * dy, (xx_ - col_x_w) * dx)
            fill_target = L - 0.3 * d_col_km
            if use_mask_fill:
                raise_here = flood_mask & landw & ~exemptw & (Zw < L) & (fill_target > Zw)
            else:
                raise_here = flood_mask & (fill_target > Zw)
            if raise_here.any():
                delta = fill_target[raise_here] - Zw[raise_here]
                fill_area_km2 = float(acellw[raise_here].sum())
                fill_vol_km3 = float((delta / 1000.0 * acellw[raise_here]).sum())
                max_raise_m = float(delta.max())
                Zw[raise_here] = fill_target[raise_here]
''', 1),
    # 5. the texture step (fix 2, unchanged), inserted right after the notch carve, before the info dict is built
    ('''        carve_stats = _carve_path(Zc_, landc_, carve_path, L, tgt_ref, thal_override=thal_use)
        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],
''',
     '''        carve_stats = _carve_path(Zc_, landc_, carve_path, L, tgt_ref, thal_override=thal_use)
        fill_tex_rec = None
        if args.fill_texture > 0 and raise_here.any():
            # [v11] fix 2: the filled plain is otherwise a featureless gradient -- add the SAME band-limited
            # (4-20 km DoG) isotropic hill texture as pass A's --interior-hill-texture, seed salted PER BASIN
            # (the sink's own full-sheet yx), target local 5 km std = AMP/2, faded to 0 over 10 km at the fill
            # edge and within 5 km of THIS basin's own carved thalweg; clamped so no filled cell goes above
            # L + AMP or into a pit more than AMP/2 below its 10 km neighbourhood mean.
            amp_t = float(args.fill_texture)
            seed_t = int(hashlib.sha256(f"interiorhills:{args.slug}:outlet:{gsy}_{gsx}".encode()).hexdigest()[:8], 16)
            rng_t = np.random.default_rng(seed_t)
            base_t = rng_t.standard_normal(Zw.shape).astype(np.float32)
            glo_t = ndimage.gaussian_filter(base_t, sigma=max(D_TEXTURE_WL_LO_KM / max(med_km, 1e-6), 1e-6))
            ghi_t = ndimage.gaussian_filter(base_t, sigma=max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6), 1e-6))
            band_t = (glo_t - ghi_t).astype(np.float64)
            band_t -= band_t[raise_here].mean()
            bstd_t = band_t[raise_here].std()
            if bstd_t > 1e-9:
                band_t /= bstd_t
            std5_t = _local_std_km(band_t, med_km, 5.0)
            med_std5_t = float(np.median(std5_t[raise_here]))
            scale_t = (amp_t * D_TEXTURE_FLAT_STD_FRAC) / np.maximum(std5_t, 0.15 * max(med_std5_t, 1e-6))
            delta_t = np.clip(band_t * scale_t, -2.0 * amp_t, 2.0 * amp_t)
            d_edge_km = ndimage.distance_transform_edt(raise_here, sampling=(dy, dx))
            w_edge_t = _smoothstep(np.clip(d_edge_km / 10.0, 0.0, 1.0))
            path_mask_w = np.zeros(Zw.shape, bool)
            for py_t, px_t in carve_path:
                pyw_t, pxw_t = py_t + ya - wya, px_t + xa - wxa
                if 0 <= pyw_t < Zw.shape[0] and 0 <= pxw_t < Zw.shape[1]:
                    path_mask_w[pyw_t, pxw_t] = True
            if path_mask_w.any():
                d_thal_km = ndimage.distance_transform_edt(~path_mask_w, sampling=(dy, dx))
                w_thal_t = _smoothstep(np.clip(d_thal_km / 5.0, 0.0, 1.0))
            else:
                w_thal_t = np.ones(Zw.shape)
            nbr10_px = max(1, int(round(10.0 / max(med_km, 1e-6))))
            nbr_mean10_t = ndimage.uniform_filter(Zw, size=nbr10_px, mode="nearest")   # pre-texture baseline
            std5_before_t = _local_std_km(Zw, med_km, 5.0)
            Zw[raise_here] = Zw[raise_here] + (delta_t * w_edge_t * w_thal_t)[raise_here]
            Zw[raise_here] = np.minimum(Zw[raise_here], L + amp_t)
            Zw[raise_here] = np.maximum(Zw[raise_here], (nbr_mean10_t - amp_t / 2.0)[raise_here])
            std5_after_t = _local_std_km(Zw, med_km, 5.0)
            def _pct_t(arr_):
                return dict(p10=round(float(np.percentile(arr_, 10)), 2), p50=round(float(np.percentile(arr_, 50)), 2),
                           p90=round(float(np.percentile(arr_, 90)), 2))
            fill_tex_rec = dict(amp_m=amp_t, seed=seed_t, cells_textured=int(raise_here.sum()),
                                std_5km_before_m=_pct_t(std5_before_t[raise_here]),
                                std_5km_after_m=_pct_t(std5_after_t[raise_here]))
        info = dict(S_m=round(S, 1), L_m=round(L, 1), col_yx=[int(col_y), int(col_x)],
''', 1),
    # 6. extend the per-basin info dict with the two fixes' own fields, before it is returned
    ('''                   notch_end_m=round(tgt_ref, 1))
        return carve_stats, info
''',
     '''                   notch_end_m=round(tgt_ref, 1))
        if args.outlet_fill_basin_mask:
            info["basin_mask_component_area_km2"] = round(basin_mask_component_area_km2, 0)
            info["basin_mask_exceeded_old_crop"] = bool(basin_mask_exceeded_old_crop)
            info["basin_mask_fallback"] = bool(basin_mask_fallback)
        if fill_tex_rec is not None:
            info["fill_texture"] = fill_tex_rec
        return carve_stats, info
''', 1),
    # 7. sheet-wide summaries for the two fixes
    ('''            total_fill_volume_km3=round(sum(c.get("fill_volume_km3", 0.0) for c in carved), 4))
    return Z.astype(np.float32)
''',
     '''            total_fill_volume_km3=round(sum(c.get("fill_volume_km3", 0.0) for c in carved), 4))
    if args.outlet_fill_basin_mask:
        comp_areas_ = [c.get("basin_mask_component_area_km2", 0.0) for c in carved]
        exceeded_ = [c.get("basin_mask_exceeded_old_crop", False) for c in carved]
        fallback_ = [c.get("basin_mask_fallback", False) for c in carved]
        report["basin_outlets"]["fill_basin_mask"] = dict(
            n_basins=len(carved), n_exceeded_old_crop=int(sum(1 for e in exceeded_ if e)),
            n_fallback=int(sum(1 for f in fallback_ if f)),
            max_component_area_km2=round(max(comp_areas_), 0) if comp_areas_ else 0.0)
    if args.fill_texture > 0:
        tex_ = [c.get("fill_texture") for c in carved if c.get("fill_texture")]
        report["basin_outlets"]["fill_texture_summary"] = dict(
            amp_m=args.fill_texture, n_basins_textured=len(tex_),
            total_cells_textured=int(sum(t["cells_textured"] for t in tex_)))
    return Z.astype(np.float32)
''', 1),
    # 8. CLI flags
    ('''    ap.add_argument("--outlet-max-notch-m", type=float, default=D_OUTLET_MAX_NOTCH_M,
                    help="[v9] --outlet-mode spill: the notch is cut no deeper than (the path's own original "
                         "barrier height S) minus this many metres, floored at the basin's own floor")
    ap.add_argument("--floor-soft-band"''',
     '''    ap.add_argument("--outlet-max-notch-m", type=float, default=D_OUTLET_MAX_NOTCH_M,
                    help="[v9] --outlet-mode spill: the notch is cut no deeper than (the path's own original "
                         "barrier height S) minus this many metres, floored at the basin's own floor")
    ap.add_argument("--outlet-fill-basin-mask", action="store_true",
                    help="[v11] fix 1 (bounded): in --outlet-mode floorfill/valley, the FILL stays inside the "
                         "connected component of the integrity basins raster (value 2 or value 3, labelled "
                         "SEPARATELY, 8-connected, never merged) that contains the sink, intersected with "
                         "Z < L -- never the raw below-L flood, which can cross into the lowlands past any "
                         "one basin. Falls back to v10's crop-clipped fill (and is counted) if the sink is "
                         "not inside any component. Off = v10's crop-clipped fill.")
    ap.add_argument("--fill-texture", type=float, default=D_FILL_TEXTURE_M,
                    help="[v11] fix 2: add the SAME band-limited (4-20 km DoG) isotropic hill texture as "
                         "--interior-hill-texture to each basin's FILLED cells (target 5 km std = AMP/2, "
                         "seed salted per basin's sink yx), faded to 0 over 10 km at the fill edge and "
                         "within 5 km of the carved thalweg; never above L+AMP, never into a pit more than "
                         "AMP/2 below the 10 km neighbourhood mean (0 = off, v10's featureless gradient fill)")
    ap.add_argument("--floor-soft-band"''', 1),
    # 9. main(): load the integrity basins raster for --outlet-fill-basin-mask too (previously --outlet-fill-spill only)
    ('''        basins_raster = None
        if a.outlet_fill_spill:
            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)
''',
     '''        basins_raster = None
        if a.outlet_fill_spill or a.outlet_fill_basin_mask:
            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)
''', 1),
    # 10. record the two new params in the report
    ('''                          "keep_endorheic", "lake_r12_drop", "outlet_mode", "outlet_max_notch_m",
                          "pass_flank_min")})''',
     '''                          "keep_endorheic", "lake_r12_drop", "outlet_mode", "outlet_max_notch_m",
                          "pass_flank_min", "outlet_fill_basin_mask", "fill_texture")})''', 1),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    raw = Path(a.src).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != SRC_SHA:
        raise SystemExit(f"REFUSED: source sha {sha} != {SRC_SHA}")
    t = raw.decode("utf-8")
    for old, new, n_exp in REPL:
        n = t.count(old)
        if n != n_exp:
            raise SystemExit(f"ANCHOR matched {n} times (need {n_exp}): {old[:80]!r}")
        t = t.replace(old, new)
    out = t.encode("utf-8")
    osha = hashlib.sha256(out).hexdigest()
    op = Path(a.out)
    if a.check:
        cur = op.read_bytes() if op.exists() else b""
        print("src", sha, "out", osha, "identical" if cur == out else "DIFFERS from on-disk")
        return
    if op.exists():
        op.unlink()
    op.write_bytes(out)
    print("src", sha, "out", osha)


if __name__ == "__main__":
    main()
