"""make_carve_windows_v4.py -- build l3_carve_windows_v4.py from v3 by exact-match replacement (v3 produced v3a).

v4 = v3 + (1) NaN-safe runoff weights (undefined runoff, e.g. on aquifer-destination cells, becomes weight 1 instead of
poisoning the accumulation so that no channel forms), and a floor-of-0.1 weight everywhere; (2) --plains-factor B
(default 1.0): a separate amplitude lever for the QUIET classes (plain, rift floor, piedmont, intermontane, lake
lowland, river mouth): pre-relief and trunk depth there scale by a x B, mountains by a alone, so the author can see the
plains at reference amplitude (ADQ-55) without pushing the mountains to C3; (3) the plate label carries B.
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:80], s.count(old))
    return s.replace(old, new)


s = (SCRIPTS / "l3_carve_windows_v3.py").read_text(encoding="utf-8")
dst = SCRIPTS / "l3_carve_windows_v4.py"
if dst.exists():
    raise SystemExit("REFUSED: l3_carve_windows_v4.py exists")
s = rep(s, '"""\nl3_carve_windows_v3.py -- v2 + (1) SOFT mean conservation',
        '"""\nl3_carve_windows_v4.py -- v3 + (1) NaN-safe runoff weights (undefined runoff no longer zeroes a basin\'s accumulation:\n'
        'the Riftlands floor carried NaN on its aquifer-destination cells and never carved in v1-v3); (2) --plains-factor B, a\n'
        'separate amplitude lever for the quiet classes (pre-relief and trunk depth x a x B; mountains x a), for ADQ-55.\n\n'
        'l3_carve_windows_v3.py -- v2 + (1) SOFT mean conservation')
s = rep(s, 'PLAINS_FROM_V13 = True', 'PLAINS_FROM_V13 = True\nPLAINS_FACTOR = 1.0     # v4: --plains-factor')
# (1) NaN-safe weights (two places: run_candidate and make_plate)
s = rep(s, '    weights = np.clip(win["runoff"] / max(float(win["runoff"][~water].mean()), 1e-6), 0.1, 3.0)\n    land_floor',
        '    rf = np.nan_to_num(win["runoff"], nan=np.nan)\n'
        '    rmean = max(float(np.nanmean(rf[~water])), 1e-6)\n'
        '    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))          # v4: NaN-safe\n'
        '    land_floor')
s = rep(s, '    weights = np.clip(win["runoff"] / max(float(win["runoff"][~np.isin(cls, (0, 1, 2))].mean()), 1e-6), 0.1, 3.0)\n',
        '    rf = win["runoff"]; rmean = max(float(np.nanmean(rf[~np.isin(cls, (0, 1, 2))])), 1e-6)\n'
        '    weights = np.where(np.isnan(rf), 1.0, np.clip(rf / rmean, 0.1, 3.0))          # v4: NaN-safe\n')
# (2) plains factor on the quiet classes' pre-relief and depth
s = rep(s, '    mountain = np.isin(cls, FAM.MOUNTAIN_CLS) & ~protect\n    quiet = np.isin(cls, FAM.QUIET_CLS) & ~protect\n    return fields, meander, mountain, quiet\n',
        '    mountain = np.isin(cls, FAM.MOUNTAIN_CLS) & ~protect\n    quiet = np.isin(cls, FAM.QUIET_CLS) & ~protect\n'
        '    if PLAINS_FACTOR != 1.0:                                   # v4: the plains lever (quiet partition classes)\n'
        '        qm = np.isin(cls, FAM.QUIET_CLS)\n'
        '        fields["prerelief"] = np.where(qm, fields["prerelief"] * PLAINS_FACTOR, fields["prerelief"])\n'
        '        fields["depth"] = np.where(qm, fields["depth"] * PLAINS_FACTOR, fields["depth"])\n'
        '    return fields, meander, mountain, quiet\n')
s = rep(s, '    ap.add_argument("--no-conserve", action="store_true", help="v1 behaviour: free carve (block means fall)")\n',
        '    ap.add_argument("--no-conserve", action="store_true", help="v1 behaviour: free carve (block means fall)")\n'
        '    ap.add_argument("--plains-factor", type=float, default=1.0, help="v4: quiet-class amplitude lever B (pre-relief, depth)")\n')
s = rep(s, '    global CONSERVE\n    CONSERVE = not a.no_conserve\n',
        '    global CONSERVE, PLAINS_FACTOR\n    CONSERVE = not a.no_conserve\n    PLAINS_FACTOR = a.plains_factor\n')
s = rep(s, '                  plains_from_v13=PLAINS_FROM_V13, families_module="cearoi_carve_families_v2",',
        '                  plains_from_v13=PLAINS_FROM_V13, plains_factor=PLAINS_FACTOR, families_module="cearoi_carve_families_v2",')
s = rep(s, '        lab = nm if nm == "base" else f"{nm} (a={CANDIDATES[nm]}): cuts',
        '        lab = nm if nm == "base" else f"{nm} (a={CANDIDATES[nm]}, plains x{PLAINS_FACTOR}): cuts')
# (3) MASKED floor smoothing: v3 blurred the canyon walls and craters into the floor edge (lifts to +650 m, drops to
#     -470 m on released cells); the smoothing now uses floor cells only (normalised convolution on the released mask)
s = rep(s, '        sm = ndimage.gaussian_filter(zs.astype(np.float64), 3.0)\n'
           '        zs = np.where(win["released"], sm, zs).astype(np.float32)\n',
        '        m = win["released"].astype(np.float64)\n'
        '        num = ndimage.gaussian_filter(zs.astype(np.float64) * m, 3.0)\n'
        '        den = ndimage.gaussian_filter(m, 3.0)\n'
        '        sm = np.where(den > 1e-3, num / np.maximum(den, 1e-3), zs)\n'
        '        zs = np.where(win["released"], sm, zs).astype(np.float32)          # v4: masked (floor-only) smoothing\n')
# (4) the diff panel scale at the 95th percentile (the 99th was set by edge extremes and hid the floor)
s = rep(s, '        amp = max(float(np.percentile(np.abs(dd), 99)), 1.0)\n', '        amp = max(float(np.percentile(np.abs(dd), 95)), 1.0)\n')
s = rep(s, '    ap.add_argument("--tag", default="v3")', '    ap.add_argument("--tag", default="v4")')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")
