"""make_carve_windows_v3.py -- build l3_carve_windows_v3.py from v2 by exact-match replacement (v2 produced v2a).

v3 = v2 + what the v2a plates showed:
  1. SOFT mean conservation: only the part of a 64-km block-mean change beyond T = 25 m (a 0.16 K lapse-equivalent,
     climate-negligible; declared) is redistributed. v2's hard conservation removed the 120-km octave of the plains
     pre-relief, the very scale that organises the drainage into large trees.
  2. RIFTLANDS FLOOR recipe by partition class (cls 10), independent of the district block (the floor's blocks carry the
     rift-highlands class, depth 350 capped to 45 but pre-relief 10 m): floor depth 40 m, pre-relief 14 m, wide flat
     troughs, meanders on; and the floor's v13 lattice bump field (visible moire at 1:1) is smoothed at 3 px on the
     RELEASED floor cells before the pre-relief (declared: the floor's fill texture is replaced by the carve's).
  3. PLAINS RE-DETAILED FROM THE v13 BASE: on unprotected plain cells (cls 12) outside the R78-2 rim band (LP: cells
     where v16 == v15) the starting surface is the v13 base, so the v14 slope-fabric comb and its comb channels are
     replaced by the pre-relief + dendritic dissection rather than buried under them. Mountains keep v14/v16.
  4. MOUNTAIN INTERIORS: a fourth "micro" scale (acc0 12 km2, depth share 0.25 of the mountain depth, V width 1.5 px)
     on partition classes 4/5 only, and the S1 fabric at 1.0 x family (v2: 0.6) inside mountain classes, so the
     smooth-topped massifs are carved into ridge-and-ravine surfaces (the reference character) instead of only their
     flanks.
  5. the network overlay on the plate at acc0 150 km2 (readable trees; the 40 km2 statistics stay in the report).
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:80], s.count(old))
    return s.replace(old, new)


s = (SCRIPTS / "l3_carve_windows_v2.py").read_text(encoding="utf-8")
dst = SCRIPTS / "l3_carve_windows_v3.py"
if dst.exists():
    raise SystemExit("REFUSED: l3_carve_windows_v3.py exists")

s = rep(s, '"""\nl3_carve_windows_v2.py -- v1 + (1) MEAN-CONSERVING carve',
        '"""\nl3_carve_windows_v3.py -- v2 + (1) SOFT mean conservation (only |block-mean dz| beyond 25 m is redistributed; the\n'
        'hard rule erased the 120-km plains pre-relief); (2) the Riftlands FLOOR recipe by partition class + its v13 lattice\n'
        'bumps smoothed on released cells; (3) PLAINS RE-DETAILED FROM THE v13 BASE (unprotected cls 12 outside the R78-2\n'
        'band); (4) a fourth micro scale + full fabric inside mountain classes; (5) network overlay at 150 km2.\n\n'
        'l3_carve_windows_v2.py -- v1 + (1) MEAN-CONSERVING carve')
s = rep(s, 'CANDIDATES = {"C1": 0.5, "C2": 1.0, "C3": 1.6}\nCONSERVE = True',
        'CANDIDATES = {"C1": 0.5, "C2": 1.0, "C3": 1.6}\nCONSERVE = True\nCONSERVE_T_M = 25.0      # v3: climate-negligible block-mean tolerance (declared)\n'
        'MICRO = ("micro", 12.0, 0.25, 0.15)   # v3: acc0 km2, depth share, width share -- mountain classes only\n'
        'RIFT_FLOOR = dict(depth=40.0, prerelief=14.0, width=8.0, floor_frac=0.5, fabric=8.0, ridge=0.0)   # v3\n'
        'PLAINS_FROM_V13 = True')

# ---- (3) plains from the v13 base: load v13 (+ v15 for LP) in load_window and build z0 -------------------------
s = rep(s, '    protect = protect0 & ~released\n',
        '    protect = protect0 & ~released\n'
        '    # v3: plains re-detailed from the v13 base (unprotected plain cells outside the R78-2 band)\n'
        '    z13 = np.asarray(np.load(hts13.parent / ("heights_v13_20260921_v5" if slug == "ela_tarem" else hts13.name) /\n'
        '                             f"{slug}_elev_v13.npy", mmap_mode="r")[sl], np.float32)\n'
        '    from_v13 = (cls == CLS["plain"]) & ~protect\n'
        '    if slug == "lp":\n'
        '        z15 = np.asarray(np.load(RF / "heights_v15_20260921_v1/lp_elev_v15.npy", mmap_mode="r")[sl], np.float32)\n'
        '        from_v13 &= (z15 == z0)\n'
        '    z_start = np.where(from_v13, z13, z0) if PLAINS_FROM_V13 else z0\n')
s = rep(s, '    return dict(slug=slug, y0=y0, x0=x0, z0=z0, cls=cls, lake_id=lake_id, protect=protect, protect0=protect0,\n'
           '                released=released,',
        '    return dict(slug=slug, y0=y0, x0=x0, z0=z0, z_start=z_start, from_v13_px=int(from_v13.sum()), cls=cls, lake_id=lake_id,\n'
        '                protect=protect, protect0=protect0, released=released,')
# start the candidate from z_start (gates still compare to z0)
s = rep(s, '    z1, pmax = prerelief(z0, fields["prerelief"] * a, protect, water, step, *keys)\n',
        '    zs = win["z_start"].copy()\n'
        '    if win["released"].any():                       # v3 (2): replace the floor\'s lattice bump texture\n'
        '        sm = ndimage.gaussian_filter(zs.astype(np.float64), 3.0)\n'
        '        zs = np.where(win["released"], sm, zs).astype(np.float32)\n'
        '    z1, pmax = prerelief(zs, fields["prerelief"] * a, protect, water, step, *keys)\n')
# ---- (2) rift floor recipe by partition class, in recipe_fields --------------------------------------------------
s = rep(s, '    fields["depth"] = np.minimum(fields["depth"], capd)\n',
        '    fields["depth"] = np.minimum(fields["depth"], capd)\n'
        '    rift = cls == 10                                    # v3: the floor recipe overrides the district block\n'
        '    for k in ("depth", "prerelief", "width", "floor_frac", "fabric", "ridge"):\n'
        '        fields[k] = np.where(rift, RIFT_FLOOR[k], fields[k])\n'
        '    meander = meander | rift\n')
s = rep(s, '    fields["prerelief"] = fields["prerelief"] * pre_share\n',
        '    fields["prerelief"] = np.where(rift, fields["prerelief"], fields["prerelief"] * pre_share)\n')
# ---- (4) micro scale in mountains + full fabric there ------------------------------------------------------------
s = rep(s, '        if sname == "fine":\n            chan_fine = chan.copy()\n    rep["dissection"] = cuts\n',
        '        if sname == "fine":\n            chan_fine = chan.copy()\n'
        '    # v3 (4): a fourth, micro scale INSIDE mountain classes only\n'
        '    zf, recv, dist_m, acc = network(z, geom, outlets, weights)\n'
        '    mdepth = np.where(mountain, fields["depth"], 0.0)\n'
        '    z, chan_micro, cmax = dissect(z, z1, acc, recv, mdepth, fields["width"], fields["floor_frac"], MICRO[1], MICRO[2], MICRO[3],\n'
        '                                  protect, land_floor, a)\n'
        '    cuts.append(dict(scale=MICRO[0], acc0_km2=MICRO[1], channel_px=int(chan_micro.sum()), max_cut_m=round(cmax, 1)))\n'
        '    rep["dissection"] = cuts\n')
s = rep(s, '    zfab, repf = OPS.op_fabric(z1, fields["fabric"] * 0.6 * a, 8.0, step, *keys, protect=protect)\n'
           '    z1 = np.minimum(zfab, z1 + (0.5 * fields["fabric"] * 0.6 * a).astype(np.float32)).astype(np.float32)\n',
        '    fab_amp = np.where(mountain, 1.0, 0.6) * fields["fabric"] * a       # v3 (4): full S1 fabric inside mountains\n'
        '    zfab, repf = OPS.op_fabric(z1, fab_amp, 8.0, step, *keys, protect=protect)\n'
        '    z1 = np.minimum(zfab, z1 + (0.5 * fab_amp).astype(np.float32)).astype(np.float32)\n')
# ---- (1) soft conservation ---------------------------------------------------------------------------------------
s = rep(s, '    sm = ndimage.gaussian_filter(mean_b, 1.0)\n',
        '    mean_b = np.sign(mean_b) * np.maximum(np.abs(mean_b) - CONSERVE_T_M, 0.0)      # v3: soft, beyond the tolerance\n'
        '    sm = ndimage.gaussian_filter(mean_b, 1.0)\n')
# ---- (5) readable network overlay --------------------------------------------------------------------------------
s = rep(s, '    net, chanmask = F5.network_stats(z, geom, outlets, 40.0)\n    rep["network"] = net\n',
        '    net, chanmask = F5.network_stats(z, geom, outlets, 40.0)\n    rep["network"] = net\n'
        '    _, chanmask = F5.network_stats(z, geom, outlets, 150.0)          # v3 (5): the overlay at 150 km2\n')
# report / names
s = rep(s, '                  conserve_block_means=CONSERVE, families_module="cearoi_carve_families_v2",',
        '                  conserve_block_means=CONSERVE, conserve_tolerance_m=CONSERVE_T_M, micro_scale=MICRO, rift_floor=RIFT_FLOOR,\n'
        '                  plains_from_v13=PLAINS_FROM_V13, families_module="cearoi_carve_families_v2",')
s = rep(s, '                    released_rift_floor_px=int(win["released"].sum()), protected_px=int(win["protect"].sum()),',
        '                    released_rift_floor_px=int(win["released"].sum()), protected_px=int(win["protect"].sum()),\n'
        '                    plains_from_v13_px=win["from_v13_px"],')
s = rep(s, '    ap.add_argument("--tag", default="v2")', '    ap.add_argument("--tag", default="v3")')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")
