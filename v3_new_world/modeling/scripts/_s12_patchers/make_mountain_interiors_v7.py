r"""make_mountain_interiors_v7.py (Builder I7, 2026-10-03) -- builds l3_mountain_interiors_v7.py from the INSTALLED
l3_mountain_interiors_v6.py (sha256 1318bf0a...fc38f), modelled on builder_I6/make_mountain_interiors_v6.py.

v7 = v6 + three precise fixes requested against the integrator's review of the v6 plate:
  1. --outlet-path-smooth KM: Gaussian-smooth the outlet Dijkstra path (physical units, endpoints fixed),
     re-sample at ~1 cell spacing, land-snap -- before the cross-section is stamped by _carve_path (unchanged).
  2. --interior-hill-texture AMP_M: band-limited (4-20 km DoG) isotropic noise on flat raised-interior floors,
     faded at the interior edge / lakes / the enforced floor; a PASS-B companion step (inside basin_outlets(),
     since PASS A has no outlet info yet) re-smooths it within 5 km of any just-carved outlet thalweg.
  3. The outlet re-pass is a pipeline change only: run PASS B a second time from its own integrity report.
All new flags default OFF => v7 is bit-exact to v6 (--dry and a real-window diff both prove it).

Usage: python make_mountain_interiors_v7.py [--check]
"""
import hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts\l3_mountain_interiors_v6.py")
OUT = HERE / "l3_mountain_interiors_v7.py"
SRC_SHA = "1318bf0a659beb0384ca6ea8e0acc473410d1fc9d320d83223a41486fa1fc38f"

REPL = [
    # ---- 1. docstring header -------------------------------------------------------------------------------------
    (r'''r"""l3_mountain_interiors_v6.py (Builder I6, 2026-10-03) -- v5 + --outlet-sanctioned-mtn (audit F109): the''',
     r'''r"""l3_mountain_interiors_v7.py (Builder I7, 2026-10-03) -- v6 + three precise fixes (integrator review of
the v6 plate, audit F109 follow-up):
  1. --outlet-path-smooth KM: the basin_outlets() Dijkstra path only steps 4-connected, so an unsmoothed thalweg
     is a stepped trench with right-angle bends. Smooths the path's (y,x) in physical units (a Gaussian along
     the path, sigma=KM, endpoints fixed), re-samples at about one cell of spacing, and land-snaps interior
     points; the carved cross-section (_carve_path) is unchanged, it just receives the smoothed path.
  2. --interior-hill-texture AMP_M: on raised interior cells (lift > 50 m) where the base was a smooth sediment
     fill (5 km-window std(Z) < AMP_M/2), adds band-limited isotropic noise (4-20 km wavelengths, a DoG of a
     stable sha256-seeded field), scaled to about AMP_M/2 local std, faded to 0 at the interior edge
     (--blend-km), never below 0.97x the enforced floor. Runs in PASS A, before raise_interior_lakes(). The
     "within 5 km of any outlet thalweg" fade cannot be computed in PASS A (no outlets exist yet) -- it is
     applied as a second step inside basin_outlets() (PASS B), which recomputes the SAME interior mask from its
     own inputs and locally re-smooths texture within 5 km of each just-carved thalweg. Both flags travel in the
     SAME CLI arg set used for pass A and pass B (as every other rule-switch here already does), so no new
     plumbing is needed between the two passes.
  3. The outlet re-pass is a PIPELINE change only (no new code): run pass B a second time, reading the FIRST
     pass B's own integrity report, to catch basins only revealed as closed once the first pass's outlets were
     carved.
All new flags default OFF => v7 is bit-exact to v6.

l3_mountain_interiors_v6.py (Builder I6, 2026-10-03) -- v5 + --outlet-sanctioned-mtn (audit F109): the'''),

    # ---- 2. VERSION -----------------------------------------------------------------------------------------------
    (r'''VERSION = "l3_mountain_interiors_v6"''',
     r'''VERSION = "l3_mountain_interiors_v7"'''),

    # ---- 3. new constants -------------------------------------------------------------------------------------
    (r'''D_OVERSIZE_SANCTIONED_KM2 = 50000.0                   # [v6] --outlet-sanctioned-mtn: a value-2 component over this is reported, not processed
SEED = 20260918''',
     r'''D_OVERSIZE_SANCTIONED_KM2 = 50000.0                   # [v6] --outlet-sanctioned-mtn: a value-2 component over this is reported, not processed
D_OUTLET_PATH_SMOOTH_KM = 0.0                         # [v7] --outlet-path-smooth: Gaussian-smooth the Dijkstra path before the carve (0 = off, v6 raw path)
D_INTERIOR_HILL_TEXTURE_M = 0.0                       # [v7] --interior-hill-texture: band-limited hill noise on flat raised interior floors (0 = off)
D_TEXTURE_WL_LO_KM = 4.0                              # [v7] the DoG band's short wavelength (km)
D_TEXTURE_WL_HI_KM = 20.0                             # [v7] the DoG band's long wavelength (km)
D_TEXTURE_FLAT_STD_FRAC = 0.5                         # [v7] texture triggers where 5 km std(Z) < this x AMP_M; also the target local std
D_TEXTURE_DEFADE_KM = 5.0                             # [v7] re-smooth any texture within this of a just-carved outlet thalweg (PASS B)
SEED = 20260918'''),

    # ---- 4. interior_floor(): return floor_min too, so the texture step can clamp against it -----------------------
    (r'''    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,
                                     components_changed=cap_components_changed)
    return Zout''',
     r'''    report["floor_crest_cap"] = dict(frac=args.floor_crest_cap, cells_changed=cap_cells_changed,
                                     components_changed=cap_components_changed)
    return Zout, floor_min       # [v7] floor_min returned so --interior-hill-texture can clamp to 0.97x it'''),

    # ---- 5. new module-level helpers + basin_outlets() signature (interior=None) -----------------------------------
    (r'''    return path[::-1]


def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,
                  basins_raster=None, lake_id=None):''',
     r'''    return path[::-1]


def _local_std_km(F, med_km, win_km):
    """[v7] fast vectorized local std of F over a win_km window (uniform_filter, not generic_filter)."""
    rad_px = max(1, int(round(win_km / max(med_km, 1e-6))))
    size = 2 * rad_px + 1
    m1 = ndimage.uniform_filter(F.astype(np.float64), size=size, mode="nearest")
    m2 = ndimage.uniform_filter(F.astype(np.float64) ** 2, size=size, mode="nearest")
    return np.sqrt(np.clip(m2 - m1 * m1, 0.0, None))


def _turn_angle_stats(path, med_km, dy, dx, bin_km=5.0, stride_km=5.0):
    """[v7] the path's max turning angle per bin_km of arc length: at each vertex of a DOWNSAMPLED copy of the
    path (about stride_km apart), the angle (deg, 0=straight, 180=reversal) between the incoming and outgoing
    segment vectors (physical units); binned by arc-length position into bin_km-wide bins, summed per bin, and
    the MAX bin total reported. The downsampling matters: ANY non-axis-aligned line on a 4-connected pixel
    grid alternates single-pixel E/S (etc) steps (a Bresenham staircase) that would otherwise swamp the
    reading with a raster artifact unrelated to the real, tens-of-km-scale right-angle bends this measures.
    Applied identically before/after smoothing, so the comparison is fair."""
    stride = max(1, int(round(stride_km / max(med_km, 1e-6))))
    pts = path[::stride]
    if pts[-1] != path[-1]:
        pts = list(pts) + [path[-1]]
    n = len(pts)
    if n < 3:
        return 0.0
    Y = np.array([p[0] for p in pts], np.float64) * dy
    X = np.array([p[1] for p in pts], np.float64) * dx
    seg = np.stack([np.diff(Y), np.diff(X)], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    v1 = seg[:-1]; v2 = seg[1:]
    n1 = np.hypot(v1[:, 0], v1[:, 1]); n2 = np.hypot(v2[:, 0], v2[:, 1])
    ok = (n1 > 1e-9) & (n2 > 1e-9)
    dot = (v1[:, 0] * v2[:, 0] + v1[:, 1] * v2[:, 1])
    cosang = np.zeros(v1.shape[0])
    cosang[ok] = np.clip(dot[ok] / (n1[ok] * n2[ok]), -1.0, 1.0)
    ang_deg = np.degrees(np.arccos(cosang))
    s_mid = s[1:-1]
    if ang_deg.size == 0 or s[-1] <= 0:
        return 0.0
    nbins = max(1, int(np.ceil(s[-1] / bin_km)))
    binned = np.zeros(nbins)
    idx = np.clip((s_mid / bin_km).astype(int), 0, nbins - 1)
    for i_, a_ in zip(idx, ang_deg):
        binned[i_] += a_
    return float(binned.max()) if binned.size else 0.0


def smooth_outlet_path(path, med_km, dy, dx, sigma_km, landc):
    """[v7] --outlet-path-smooth: the raw Dijkstra path (4-connected steps -- a stepped trench with right-angle
    bends) is smoothed in physical units before the cross-section is stamped: a Gaussian along the path (sigma
    = sigma_km, endpoints FIXED at the original sink and target), re-sampled at about one cell of spacing, with
    off-land interior points snapped to the nearest land cell (distance_transform_edt). The thalweg stays
    strictly descending because _carve_path interpolates it by the new path's own cumulative arc length, which
    is non-decreasing by construction; exact-duplicate consecutive points (possible after smoothing a sharp
    bend) are removed so no flat step remains. Returns (new_path, report_dict); on a degenerate input (too
    short / zero arc length) returns the ORIGINAL path unchanged with report_dict=None."""
    n0 = len(path)
    turn_before = _turn_angle_stats(path, med_km, dy, dx)
    if sigma_km <= 0 or n0 < 3:
        return path, None
    Y0 = np.array([p[0] for p in path], np.float64)
    X0 = np.array([p[1] for p in path], np.float64)
    sigma_px = max(sigma_km / max(med_km, 1e-6), 1e-6)
    Ys = ndimage.gaussian_filter1d(Y0, sigma=sigma_px, mode="nearest")
    Xs = ndimage.gaussian_filter1d(X0, sigma=sigma_px, mode="nearest")
    Ys[0], Xs[0] = Y0[0], X0[0]
    Ys[-1], Xs[-1] = Y0[-1], X0[-1]
    seg = np.stack([np.diff(Ys) * dy, np.diff(Xs) * dx], axis=1)
    s = np.concatenate([[0.0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    total = float(s[-1])
    if total <= 1e-6:
        return path, None
    n_new = max(2, int(round(total / max(med_km, 1e-6))) + 1)
    targets = np.linspace(0.0, total, n_new)
    Yr = np.interp(targets, s, Ys)
    Xr = np.interp(targets, s, Xs)
    H, W = landc.shape
    Yi = np.clip(np.round(Yr).astype(np.int64), 0, H - 1)
    Xi = np.clip(np.round(Xr).astype(np.int64), 0, W - 1)
    Yi[0], Xi[0] = path[0]
    Yi[-1], Xi[-1] = path[-1]
    n_snapped = 0
    if not landc.all():
        _, (iy_land, ix_land) = ndimage.distance_transform_edt(~landc, return_indices=True)
        for i_ in range(1, n_new - 1):
            if not landc[Yi[i_], Xi[i_]]:
                Yi[i_], Xi[i_] = iy_land[Yi[i_], Xi[i_]], ix_land[Yi[i_], Xi[i_]]
                n_snapped += 1
    new_path = []
    for yy, xx in zip(Yi.tolist(), Xi.tolist()):
        if not new_path or (yy, xx) != new_path[-1]:
            new_path.append((yy, xx))
    if len(new_path) < 2:
        return path, None
    turn_after = _turn_angle_stats(new_path, med_km, dy, dx)
    rec = dict(sigma_km=sigma_km, n_cells_before=n0, n_cells_after=len(new_path), land_snapped=n_snapped,
              max_turn_deg_per_5km_before=round(turn_before, 1), max_turn_deg_per_5km_after=round(turn_after, 1))
    return new_path, rec


def add_interior_hill_texture(Z, Z_pre, interior, land, lake_id, floor_min, a_cell, med_km, dy, dx, slug, args, report):
    """[v7] --interior-hill-texture AMP_M (R121-2 "raised plains with some hill character", R19 variance about
    100 m): on raised interior cells (lift = Z - Z_pre > 50 m) where the base was a smooth sediment fill (5
    km-window std(Z) < AMP_M/2), adds band-limited isotropic noise (a difference-of-Gaussians band-pass of a
    stable sha256-seeded field, short/long cutoff D_TEXTURE_WL_LO_KM / D_TEXTURE_WL_HI_KM = 4/20 km) scaled so
    its own 5 km-window std reaches about AMP_M/2 on the flat cells; faded to 0 over --blend-km at the interior
    edge (the same smoothstep distance-to-interior taper interior_floor uses) and set to exactly 0 on lake
    cells (R123-2 lakes rise with R12, not with texture) -- the interior mask already excludes every other
    exempt / protected cell, so no second mask is needed there; never lets a textured cell fall below 0.97x
    the enforced floor. The "within 5 km of an outlet thalweg" fade is NOT possible here (pass A has no outlet
    info yet) -- it is applied later, in basin_outlets() / PASS B, by _defade_texture_near_thalweg()."""
    amp = float(args.interior_hill_texture)
    lift = Z - Z_pre
    raised_mask = interior & land & (lift > 50.0)
    rep = dict(applied_m=amp, wavelengths_km=[D_TEXTURE_WL_LO_KM, D_TEXTURE_WL_HI_KM], cells_textured=0)
    if amp <= 0 or not raised_mask.any():
        report["interior_hill_texture"] = rep
        return Z
    std5_pre = _local_std_km(Z, med_km, 5.0)
    flat_mask = raised_mask & (std5_pre < amp * D_TEXTURE_FLAT_STD_FRAC)
    texture_mask = flat_mask & (lake_id <= 0)
    floor_pinned_v6 = float((raised_mask & (np.abs(Z - floor_min) < 1.0)).sum()) / max(1, int(raised_mask.sum()))
    if not texture_mask.any():
        rep["floor_pinned_share_v6"] = round(floor_pinned_v6, 4)
        rep["floor_pinned_share_v7"] = round(floor_pinned_v6, 4)
        report["interior_hill_texture"] = rep
        return Z
    seed = int(hashlib.sha256(("interiorhills:" + slug).encode()).hexdigest()[:8], 16)
    rng2 = np.random.default_rng(seed)
    base_noise = rng2.standard_normal(Z.shape).astype(np.float32)
    g_lo = ndimage.gaussian_filter(base_noise, sigma=max(D_TEXTURE_WL_LO_KM / max(med_km, 1e-6), 1e-6))
    g_hi = ndimage.gaussian_filter(base_noise, sigma=max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6), 1e-6))
    band = (g_lo - g_hi).astype(np.float64)
    band -= band[texture_mask].mean()
    bstd = band[texture_mask].std()
    if bstd > 1e-9:
        band /= bstd
    band_std5 = _local_std_km(band, med_km, 5.0)
    med_band_std5 = float(np.median(band_std5[texture_mask])) if texture_mask.any() else 0.0
    # [v7] PER-PIXEL (not one sheet-wide scalar) normalization: a difference-of-Gaussians band-pass carries real
    # low-frequency content near its 20 km cutoff, so a single global scale (amp/2 over the MEDIAN local std)
    # let some basins -- wherever the band's own local variability happened to run low, so a big global scale was
    # needed to bring the TYPICAL cell up to amp/2 -- inherit a much larger low-frequency swing elsewhere (a
   # 300+ m excursion was measured on a flat ET sediment fill with amp=100 before this fix). Scaling PER PIXEL by
    # that pixel's own local std keeps every textured cell's 5 km neighbourhood close to the SAME target
    # (amp x D_TEXTURE_FLAT_STD_FRAC), and a hard clip at 2x amp is kept as a safety bound regardless.
    scale_field = (amp * D_TEXTURE_FLAT_STD_FRAC) / np.maximum(band_std5, 0.15 * max(med_band_std5, 1e-6))
    texture_field = band * scale_field
    d_from_int = ndimage.distance_transform_edt(~interior, sampling=(dy, dx))
    w_edge = 1.0 - _smoothstep(np.clip(d_from_int / max(args.blend_km, 1e-6), 0.0, 1.0))
    delta = np.clip(texture_field * w_edge, -2.0 * amp, 2.0 * amp)
    Z2 = Z.copy()
    Z2[texture_mask] = Z[texture_mask] + delta[texture_mask]
    Z2[texture_mask] = np.maximum(Z2[texture_mask], 0.97 * floor_min[texture_mask])
    std5_post = _local_std_km(Z2, med_km, 5.0)
    floor_pinned_v7 = float((raised_mask & (np.abs(Z2 - floor_min) < 1.0)).sum()) / max(1, int(raised_mask.sum()))

    def _pct(arr_):
        return dict(p10=round(float(np.percentile(arr_, 10)), 2), p50=round(float(np.percentile(arr_, 50)), 2),
                   p90=round(float(np.percentile(arr_, 90)), 2))
    rep.update(cells_textured=int(texture_mask.sum()), seed=seed,
              std_5km_before_m=_pct(std5_pre[raised_mask]), std_5km_after_m=_pct(std5_post[raised_mask]),
              floor_pinned_share_v6=round(floor_pinned_v6, 4), floor_pinned_share_v7=round(floor_pinned_v7, 4))
    report["interior_hill_texture"] = rep
    return Z2.astype(np.float32)


def _defade_texture_near_thalweg(Zc, path, interior_c, landc, med_km, dy, dx, defade_km=D_TEXTURE_DEFADE_KM):
    """[v7] the --interior-hill-texture "within 5 km of any outlet thalweg" fade: run from basin_outlets() AFTER
    a path's own cross-section carve, on the SAME crop. Builds a distance-to-path field (EDT), fades a local
    smoothing (sigma about the texture band's long wavelength) from full weight at the thalweg to 0 at
    defade_km, and blends it in only on interior land cells (the corridor's own carved cells are already set
    by _carve_path and are left alone here -- this only smooths the fringe the cross-section did not directly
    touch)."""
    if not path or not interior_c.any():
        return 0, 0.0
    H, W = Zc.shape
    path_mask = np.zeros((H, W), bool)
    for py, px in path:
        if 0 <= py < H and 0 <= px < W:
            path_mask[py, px] = True
    if not path_mask.any():
        return 0, 0.0
    dist_km = ndimage.distance_transform_edt(~path_mask, sampling=(dy, dx))
    fade = 1.0 - _smoothstep(np.clip(dist_km / max(defade_km, 1e-6), 0.0, 1.0))
    apply_mask = interior_c & landc & (fade > 0.01) & ~path_mask
    if not apply_mask.any():
        return 0, 0.0
    sigma_px = max(D_TEXTURE_WL_HI_KM / max(med_km, 1e-6) / 2.0, 1.0)
    Zsmooth = ndimage.gaussian_filter(Zc, sigma=sigma_px, mode="nearest")
    before = Zc[apply_mask].copy()
    blended = fade[apply_mask] * Zsmooth[apply_mask] + (1.0 - fade[apply_mask]) * Zc[apply_mask]
    Zc[apply_mask] = blended
    max_change = float(np.abs(blended - before).max()) if before.size else 0.0
    return int(apply_mask.sum()), round(max_change, 3)


def basin_outlets(Z_in, land, mtn, a_cell, med_km, dy, dx, args, report, basins, keep_sinks, sea_mask=None,
                  basins_raster=None, lake_id=None, interior=None):'''),

    # ---- 6. the normal carve branch: smooth the path, defade the texture, report both -----------------------------
    (r'''        tgt_z = float(Zc[path[-1]])
        npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)
        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())
        Z[ya:yb, xa:xb] = Zc
        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),
                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),
                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))
        if args.outlet_side_deg > 0:
            crec["side_deg_design"] = round(args.outlet_side_deg, 1)
            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)
            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)
        if args.outlet_slope_limit > 0:
            sl_it, sl_n, sl_maxlow, sl_after = _enforce_slope_corridor(Zc, touched, landc, args.outlet_slope_limit)
            crec["slope_limit_iterations"] = sl_it
            crec["slope_limit_cells_lowered"] = sl_n
            crec["slope_limit_max_lower_m"] = sl_maxlow
            crec["max_side_slope_deg_after"] = sl_after
        carved.append(crec)''',
     r'''        if args.outlet_path_smooth > 0:
            path, smooth_rec = smooth_outlet_path(path, med_km, dy, dx, args.outlet_path_smooth, landc)
        else:
            smooth_rec = None
        tgt_z = float(Zc[path[-1]])
        npath, total, max_r_cut_km, max_side_deg_measured, touched = _carve_path(Zc, landc, path, floor, tgt_z)
        rim_cut = float((Z_in[ya:yb, xa:xb] - Zc).max())
        if args.interior_hill_texture > 0 and interior is not None and interior.any():
            defade_n, defade_max = _defade_texture_near_thalweg(Zc, path, interior[ya:yb, xa:xb], landc, med_km, dy, dx)
        else:
            defade_n, defade_max = 0, 0.0
        Z[ya:yb, xa:xb] = Zc
        crec = dict(yx=[gsy, gsx], report_yx=[y0, x0], area_km2=round(b["area_km2"], 0),
                   floor_m=round(floor, 1), outlet_to_m=round(tgt_z, 1), rim_cut_m=round(rim_cut, 1),
                   path_cells=int(npath), path_km=round(total, 1), half_width_km=round(args.outlet_w_km, 1))
        if args.outlet_side_deg > 0:
            crec["side_deg_design"] = round(args.outlet_side_deg, 1)
            crec["max_side_slope_deg_measured"] = round(max_side_deg_measured, 1)
            crec["top_width_km"] = round(2.0 * max_r_cut_km, 2)
        if args.outlet_slope_limit > 0:
            sl_it, sl_n, sl_maxlow, sl_after = _enforce_slope_corridor(Zc, touched, landc, args.outlet_slope_limit)
            crec["slope_limit_iterations"] = sl_it
            crec["slope_limit_cells_lowered"] = sl_n
            crec["slope_limit_max_lower_m"] = sl_maxlow
            crec["max_side_slope_deg_after"] = sl_after
        if smooth_rec is not None:
            crec["path_smooth"] = smooth_rec
        if defade_n:
            crec["texture_defade_cells"] = defade_n
            crec["texture_defade_max_change_m"] = defade_max
        carved.append(crec)'''),

    # ---- 7. the fill-spill branch: smooth path2, defade the texture, report both -----------------------------------
    (r'''                        path2 = _dijkstra_saddle(Zc, start2, cand_mask, cap_px=None) if cand_mask.any() else None
                        if path2:
                            ty, tx = path2[-1]
                            target_level = float(Zc[ty, tx])
                            spill_level = target_level + args.spill_margin_m
                            fillm = this_basin_crop & (Zc < spill_level)
                            if fillm.any():
                                depth_m = spill_level - Zc[fillm]
                                fill_area_km2 = float(a_cell[ya:yb, xa:xb][fillm].sum())
                                fill_vol_km3 = float((depth_m / 1000.0 * a_cell[ya:yb, xa:xb][fillm]).sum())
                                max_raise = float(depth_m.max())
                                Zc[fillm] = spill_level
                                # the carve reuses the SAME path2 (found pre-fill): it overwrites the
                                # thalweg by interpolated level regardless of the path cells' prior
                                # elevation, so re-routing after the fill is unnecessary (path2 is
                                # already known truthy from the check above)
                                if path2:
                                    npath2, total2, _mrc2, mside2, touched2 = _carve_path(Zc, landc, path2,
                                                                                          spill_level, target_level)
                                    filled_rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0),
                                                      floor_m=round(floor, 1), spill_level_m=round(spill_level, 1),
                                                      target_level_m=round(target_level, 1),
                                                      fill_area_km2=round(fill_area_km2, 0),
                                                      fill_volume_km3=round(fill_vol_km3, 3),
                                                      max_raise_m=round(max_raise, 1),
                                                      outlet_path_cells=int(npath2), outlet_path_km=round(total2, 1),
                                                      max_side_slope_deg_measured=round(mside2, 1))
                                    if args.outlet_slope_limit > 0:
                                        sl_it2, sl_n2, sl_maxlow2, sl_after2 = _enforce_slope_corridor(
                                            Zc, touched2, landc, args.outlet_slope_limit)
                                        filled_rec["slope_limit_iterations"] = sl_it2
                                        filled_rec["slope_limit_cells_lowered"] = sl_n2
                                        filled_rec["slope_limit_max_lower_m"] = sl_maxlow2
                                        filled_rec["max_side_slope_deg_after"] = sl_after2''',
     r'''                        path2 = _dijkstra_saddle(Zc, start2, cand_mask, cap_px=None) if cand_mask.any() else None
                        if path2:
                            if args.outlet_path_smooth > 0:
                                path2, smooth_rec2 = smooth_outlet_path(path2, med_km, dy, dx,
                                                                        args.outlet_path_smooth, landc)
                            else:
                                smooth_rec2 = None
                            ty, tx = path2[-1]
                            target_level = float(Zc[ty, tx])
                            spill_level = target_level + args.spill_margin_m
                            fillm = this_basin_crop & (Zc < spill_level)
                            if fillm.any():
                                depth_m = spill_level - Zc[fillm]
                                fill_area_km2 = float(a_cell[ya:yb, xa:xb][fillm].sum())
                                fill_vol_km3 = float((depth_m / 1000.0 * a_cell[ya:yb, xa:xb][fillm]).sum())
                                max_raise = float(depth_m.max())
                                Zc[fillm] = spill_level
                                # the carve reuses the SAME path2 (found pre-fill): it overwrites the
                                # thalweg by interpolated level regardless of the path cells' prior
                                # elevation, so re-routing after the fill is unnecessary (path2 is
                                # already known truthy from the check above)
                                if path2:
                                    npath2, total2, _mrc2, mside2, touched2 = _carve_path(Zc, landc, path2,
                                                                                          spill_level, target_level)
                                    filled_rec = dict(yx=[gsy, gsx], area_km2=round(b["area_km2"], 0),
                                                      floor_m=round(floor, 1), spill_level_m=round(spill_level, 1),
                                                      target_level_m=round(target_level, 1),
                                                      fill_area_km2=round(fill_area_km2, 0),
                                                      fill_volume_km3=round(fill_vol_km3, 3),
                                                      max_raise_m=round(max_raise, 1),
                                                      outlet_path_cells=int(npath2), outlet_path_km=round(total2, 1),
                                                      max_side_slope_deg_measured=round(mside2, 1))
                                    if args.outlet_slope_limit > 0:
                                        sl_it2, sl_n2, sl_maxlow2, sl_after2 = _enforce_slope_corridor(
                                            Zc, touched2, landc, args.outlet_slope_limit)
                                        filled_rec["slope_limit_iterations"] = sl_it2
                                        filled_rec["slope_limit_cells_lowered"] = sl_n2
                                        filled_rec["slope_limit_max_lower_m"] = sl_maxlow2
                                        filled_rec["max_side_slope_deg_after"] = sl_after2
                                    if smooth_rec2 is not None:
                                        filled_rec["path_smooth"] = smooth_rec2
                                    if args.interior_hill_texture > 0 and interior is not None and interior.any():
                                        defade_n2, defade_max2 = _defade_texture_near_thalweg(
                                            Zc, path2, interior[ya:yb, xa:xb], landc, med_km, dy, dx)
                                        if defade_n2:
                                            filled_rec["texture_defade_cells"] = defade_n2
                                            filled_rec["texture_defade_max_change_m"] = defade_max2'''),

    # ---- 8. the sheet-wide summary: path-smooth + texture-defade blocks before the return --------------------------
    (r'''        if args.outlet_slope_limit > 0:
            # [v4] --outlet-slope-limit was enforced PER OUTLET, right after each one's own carve (on
            # exactly the cells it changed -- see _enforce_slope_corridor); this is the sheet-wide summary.
            recs_sl = carved + filled
            afters = [r_.get("max_side_slope_deg_after", 0.0) for r_ in recs_sl]
            lowered = [r_.get("slope_limit_cells_lowered", 0) for r_ in recs_sl]
            maxlow = [r_.get("slope_limit_max_lower_m", 0.0) for r_ in recs_sl]
            report["basin_outlets"]["outlet_slope_limit"] = dict(
                deg_limit=args.outlet_slope_limit, n_outlets=len(recs_sl),
                total_cells_lowered=int(sum(lowered)), max_lower_m=round(max(maxlow), 1) if maxlow else 0.0,
                max_slope_after_deg_overall=round(max(afters), 1) if afters else 0.0,
                gate_ok=bool(not afters or max(afters) <= args.outlet_slope_limit + 2.0))
    return Z.astype(np.float32)''',
     r'''        if args.outlet_slope_limit > 0:
            # [v4] --outlet-slope-limit was enforced PER OUTLET, right after each one's own carve (on
            # exactly the cells it changed -- see _enforce_slope_corridor); this is the sheet-wide summary.
            recs_sl = carved + filled
            afters = [r_.get("max_side_slope_deg_after", 0.0) for r_ in recs_sl]
            lowered = [r_.get("slope_limit_cells_lowered", 0) for r_ in recs_sl]
            maxlow = [r_.get("slope_limit_max_lower_m", 0.0) for r_ in recs_sl]
            report["basin_outlets"]["outlet_slope_limit"] = dict(
                deg_limit=args.outlet_slope_limit, n_outlets=len(recs_sl),
                total_cells_lowered=int(sum(lowered)), max_lower_m=round(max(maxlow), 1) if maxlow else 0.0,
                max_slope_after_deg_overall=round(max(afters), 1) if afters else 0.0,
                gate_ok=bool(not afters or max(afters) <= args.outlet_slope_limit + 2.0))
    if args.outlet_path_smooth > 0:
        # [v7] the path-smoothing summary: turning angle before/after (max over any 5 km arc-length bin) and
        # the max side slope measured on the smoothed cross-sections, gated at 32 deg (looser than the
        # --outlet-slope-limit 30 deg enforcement, to allow for corner measurement noise).
        recs_ps = [c.get("path_smooth") for c in carved if c.get("path_smooth")] + \
                  [f.get("path_smooth") for f in filled if f.get("path_smooth")]
        turns_before = [r_["max_turn_deg_per_5km_before"] for r_ in recs_ps]
        turns_after = [r_["max_turn_deg_per_5km_after"] for r_ in recs_ps]
        sides_ps = [c.get("max_side_slope_deg_measured", 0.0) for c in carved] + \
                   [f.get("max_side_slope_deg_measured", 0.0) for f in filled]
        report["basin_outlets"]["path_smooth"] = dict(
            sigma_km=args.outlet_path_smooth, n_outlets=len(recs_ps),
            max_turn_deg_per_5km_before=round(max(turns_before), 1) if turns_before else 0.0,
            max_turn_deg_per_5km_after=round(max(turns_after), 1) if turns_after else 0.0,
            max_side_slope_deg_overall=round(max(sides_ps), 1) if sides_ps else 0.0,
            side_slope_gate_32_ok=bool(not sides_ps or max(sides_ps) <= 32.0))
    if args.interior_hill_texture > 0:
        defd = [c.get("texture_defade_cells", 0) for c in carved] + [f.get("texture_defade_cells", 0) for f in filled]
        defm = [c.get("texture_defade_max_change_m", 0.0) for c in carved] + \
               [f.get("texture_defade_max_change_m", 0.0) for f in filled]
        report["basin_outlets"]["texture_defade"] = dict(
            defade_km=D_TEXTURE_DEFADE_KM, total_cells=int(sum(defd)),
            max_change_m=round(max(defm), 2) if defm else 0.0)
    return Z.astype(np.float32)'''),

    # ---- 9. new CLI args --------------------------------------------------------------------------------------
    (r'''    ap.add_argument("--outlet-sanctioned-mtn", action="store_true",
                    help="[v6] ALSO take the integrity producer's own SANCTIONED basins (raster value 2, "
                         "taken ALONE, 8-connected -- never merged with value 3 unresolved) as outlet "
                         "candidates when area >= basin-min-km2 and they pass the same in-mountain test as "
                         "every other candidate (R117-9, audit F109); a component > 50,000 km2 is reported "
                         "under oversize_sanctioned and skipped; a lowland sanctioned basin stays untouched "
                         "(ADQ-109)")
    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")''',
     r'''    ap.add_argument("--outlet-sanctioned-mtn", action="store_true",
                    help="[v6] ALSO take the integrity producer's own SANCTIONED basins (raster value 2, "
                         "taken ALONE, 8-connected -- never merged with value 3 unresolved) as outlet "
                         "candidates when area >= basin-min-km2 and they pass the same in-mountain test as "
                         "every other candidate (R117-9, audit F109); a component > 50,000 km2 is reported "
                         "under oversize_sanctioned and skipped; a lowland sanctioned basin stays untouched "
                         "(ADQ-109)")
    ap.add_argument("--outlet-path-smooth", type=float, default=D_OUTLET_PATH_SMOOTH_KM,
                    help="[v7] Gaussian-smooth the outlet Dijkstra path (sigma, km; physical units; endpoints "
                         "fixed) before the cross-section carve, re-sampled at about 1 cell spacing, "
                         "land-snapped (0 = off, the v6 raw stepped path)")
    ap.add_argument("--interior-hill-texture", type=float, default=D_INTERIOR_HILL_TEXTURE_M,
                    help="[v7] add band-limited (4-20 km) isotropic hill noise, amplitude AMP_M, to raised "
                         "interior cells whose base was a smooth sediment fill (5 km std(Z) < AMP_M/2); faded "
                         "at the interior edge, zero on lakes, never below 0.97x the enforced floor; a second "
                         "pass-B step re-smooths it within 5 km of any carved outlet thalweg (0 = off)")
    ap.add_argument("--basin-report", help="a drainage-integrity dir to read raised closed basins from")'''),

    # ---- 10. main(): interior_floor now returns floor_min too; add the texture call before the lakes --------------
    (r'''        interior, mtn_frac_i = share_interior(mtn, land, water, exempt, cls, med_km, a, report)
        Z = interior_floor(Z, cls, land, mtn, water, exempt, interior, no_wall, area, med_km, dy, dx, a, report)
        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,
                                            lake_r12_all=a.lake_r12_all, lake_r12_delta=a.lake_r12_delta)''',
     r'''        interior, mtn_frac_i = share_interior(mtn, land, water, exempt, cls, med_km, a, report)
        Z, floor_min_arr = interior_floor(Z, cls, land, mtn, water, exempt, interior, no_wall, area, med_km, dy, dx, a, report)
        if a.interior_hill_texture > 0:
            # [v7] --interior-hill-texture: PASS A, BEFORE the lakes are set (R121-2 order)
            Z = add_interior_hill_texture(Z, Z_in, interior, land, lake_id, floor_min_arr, area, med_km, dy, dx,
                                          a.slug, a, report)
        lake_changed = raise_interior_lakes(Z, Z_in, mtn_frac_i, cls, land, lake_id, interior, area, med_km, a, report,
                                            lake_r12_all=a.lake_r12_all, lake_r12_delta=a.lake_r12_delta)'''),

    # ---- 11. main(): basin_outlets() gets the interior mask (recomputed in PASS B when needed) ---------------------
    (r'''    if a.basin_outlets and not hard_exempt:
        if not a.basin_report:
            raise SystemExit("REFUSED: --basin-outlets needs --basin-report DIR")
        r_mf = max(1, int(round(a.mf_radius_km / med_km)))
        mtn_frac = ndimage.uniform_filter(mtn.astype(np.float32), size=2 * r_mf + 1, mode="nearest")
        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,
                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report,
                            cls=cls, derive_sanctioned_mtn=a.outlet_sanctioned_mtn)
        keep = endorheic_balance(basins, a.l8, a.slug, land, area, dy, dx, a.keep_endorheic, report)
        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None
        basins_raster = None
        if a.outlet_fill_spill:
            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)
            if bfile is not None:
                braw = np.load(bfile)
                if braw.shape == full_shape:
                    basins_raster = crop(braw)
                elif braw.shape == (H, W):
                    basins_raster = braw
        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,
                          basins_raster=basins_raster, lake_id=lake_id)''',
     r'''    if a.basin_outlets and not hard_exempt:
        if not a.basin_report:
            raise SystemExit("REFUSED: --basin-outlets needs --basin-report DIR")
        r_mf = max(1, int(round(a.mf_radius_km / med_km)))
        mtn_frac = ndimage.uniform_filter(mtn.astype(np.float32), size=2 * r_mf + 1, mode="nearest")
        basins = read_basins(a.basin_report, mtn_frac, a.mf_thresh, exempt, H, W, oy=y0, ox=x0,
                            derive_full=a.outlet_to_sea, area_cell=area, Z_for_derive=Z, report=report,
                            cls=cls, derive_sanctioned_mtn=a.outlet_sanctioned_mtn)
        keep = endorheic_balance(basins, a.l8, a.slug, land, area, dy, dx, a.keep_endorheic, report)
        sea_mask = np.isin(cls, [OCEAN]) if a.outlet_to_sea else None
        basins_raster = None
        if a.outlet_fill_spill:
            bfile = next(Path(a.basin_report).glob("*_integrity_basins.npy"), None)
            if bfile is not None:
                braw = np.load(bfile)
                if braw.shape == full_shape:
                    basins_raster = crop(braw)
                elif braw.shape == (H, W):
                    basins_raster = braw
        # [v7] --interior-hill-texture's PASS-B defade needs the interior mask; recompute it here (from this
        # run's own inputs) when PASS A did not already build it (pass A and pass B are separate processes).
        interior_bo = interior
        if a.interior_hill_texture > 0 and not interior_bo.any():
            interior_bo, _ = share_interior(mtn, land, water, exempt, cls, med_km, a, {})
        Z = basin_outlets(Z, land, mtn, area, med_km, dy, dx, a, report, basins, keep, sea_mask=sea_mask,
                          basins_raster=basins_raster, lake_id=lake_id, interior=interior_bo)'''),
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
