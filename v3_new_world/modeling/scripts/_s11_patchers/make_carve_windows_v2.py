"""make_carve_windows_v2.py -- build l3_carve_windows_v2.py (+ cearoi_carve_families_v2.py) from v1 by exact-match
replacement (v1 has produced generation v1a and is never edited in place).

v2 = v1 + THREE things learned on the lp_mountain plate (carve_windows_20260924_v1a):
  1. MEAN-CONSERVING CARVE (R82-1: "shouldnt change L8 enough to impact the climate feed back loop"): the v1 carve
     lowered 64-km block means by up to 237 / 467 / 839 m (C1/C2/C3) in mountain blocks, which the climate grid (50 km)
     would see as a 1.5-5 K lapse change and a different orographic slope. v2 redistributes relief WITHIN each climate
     cell: after the carve, the block-mean change (unprotected cells, 64-km blocks, smoothed one block) is added back to
     the unprotected cells, then the authored ceilings (envelopes, lone stamps) clamp; the residual is reported.
     Crests therefore stay at the approved datum (up to their envelopes) and valleys carry the relief.
  2. PLAINS PRE-RELIEF large enough to organise the drainage: the plain's coast-distance ramp drops ~30 m over the v1
     60-km base wavelength, so the +/-11-35 m pre-relief left the rivers ramp-directed (the comb survived). v2 uses a
     120-km base wavelength and 40 m (plain_humid) / 30 m (river-mouth 10, piedmont 18, intermontane 16, lake lowland
     24) at a = 1, still mean-zero and tapered off protected cells.
  3. the reference tile follows the 1:1 CROP's dominant class, not the window's.
"""
from pathlib import Path

SCRIPTS = Path(r"C:\Users\Zakalwe\Documents\Claude\Projects\Cëaroi Worldbuilding\v3_new_world\modeling\scripts")


def rep(s, old, new, count=1):
    assert s.count(old) == count, (old[:70], s.count(old))
    return s.replace(old, new)


# ---- families v2 -------------------------------------------------------------------------------------------------
f = (SCRIPTS / "cearoi_carve_families_v1.py").read_text(encoding="utf-8")
dstf = SCRIPTS / "cearoi_carve_families_v2.py"
if dstf.exists():
    raise SystemExit("REFUSED: cearoi_carve_families_v2.py exists")
f = rep(f, '"""cearoi_carve_families_v1.py -- the S11 carve\'s PROVINCE RECIPES',
        '"""cearoi_carve_families_v2.py -- v1 + larger plains pre-relief (40 m plain_humid at a = 1, 120-km base wavelength in the\n'
        'pilot v2) so the drainage organises instead of following the coast-distance ramp (the v1a plate kept the comb).\n\n'
        'cearoi_carve_families_v1.py -- the S11 carve\'s PROVINCE RECIPES')
f = rep(f, '    6:  dict(family="plain_humid",  depth=30,  prerelief=22,', '    6:  dict(family="plain_humid",  depth=30,  prerelief=40,')
f = rep(f, '    12: dict(family="piedmont",     depth=70,  prerelief=12,', '    12: dict(family="piedmont",     depth=70,  prerelief=18,')
f = rep(f, '    13: dict(family="intermontane", depth=45,  prerelief=10,', '    13: dict(family="intermontane", depth=45,  prerelief=16,')
f = rep(f, '    7:  dict(family="lake_lowland", depth=20,  prerelief=16,', '    7:  dict(family="lake_lowland", depth=20,  prerelief=24,')
f = rep(f, '    15: dict(family="river_mouth",  depth=14,  prerelief=6,', '    15: dict(family="river_mouth",  depth=14,  prerelief=10,')
f = rep(f, '    3:  dict(family="dissected",    depth=260, prerelief=15,', '    3:  dict(family="dissected",    depth=260, prerelief=22,')
dstf.write_text(f, encoding="utf-8")
print("wrote", dstf.name)

# ---- pilot v2 ----------------------------------------------------------------------------------------------------
s = (SCRIPTS / "l3_carve_windows_v1.py").read_text(encoding="utf-8")
dst = SCRIPTS / "l3_carve_windows_v2.py"
if dst.exists():
    raise SystemExit("REFUSED: l3_carve_windows_v2.py exists")
s = rep(s, '"""\nl3_carve_windows_v1.py -- the S11 CARVE PILOT on frozen windows',
        '"""\nl3_carve_windows_v2.py -- v1 + (1) MEAN-CONSERVING carve: the 64-km block-mean change is redistributed back onto the\n'
        'unprotected cells of each block (smoothed one block), then the authored ceilings clamp, so the climate grid sees the\n'
        'approved cell means (R82-1); residual reported. (2) plains pre-relief 120-km base wavelength + families v2 amplitudes.\n'
        '(3) the reference tile follows the 1:1 crop\'s dominant class. --no-conserve reproduces v1\'s free carve.\n\n'
        'l3_carve_windows_v1.py -- the S11 CARVE PILOT on frozen windows')
s = rep(s, 'import cearoi_carve_families_v1 as FAM        # noqa: E402', 'import cearoi_carve_families_v2 as FAM        # noqa: E402')
s = rep(s, '    scale_px = max(4.0, 60.0 / step)                      # 60 km down to ~2 px over 5 octaves',
        '    scale_px = max(4.0, 120.0 / step)                     # v2: 120 km down to ~4 px over 5 octaves')
# conserve block means: a new operator + call before the clamp
s = rep(s, 'def lake_beds(cls, lake_id, valley_lake, terminal_lake, area_km2, *keys):',
        'def conserve_block_means(z, z0, protect, step, block_km=64.0):\n'
        '    """v2: add back each 64-km block\'s mean change (unprotected cells) so the climate cell means are conserved;\n'
        '    the per-block correction is smoothed one block and interpolated, so no seams. Returns (z, max |block mean dz| before)."""\n'
        '    H, W = z.shape\n'
        '    b = max(4, int(round(block_km / step)))\n'
        '    dz = np.where(protect, 0.0, z.astype(np.float64) - z0)\n'
        '    cnt = (~protect).astype(np.float64)\n'
        '    hb, wb = -(-H // b), -(-W // b)\n'
        '    S = np.zeros((hb, wb)); C = np.zeros((hb, wb))\n'
        '    for i in range(hb):\n'
        '        for j in range(wb):\n'
        '            S[i, j] = dz[i * b:(i + 1) * b, j * b:(j + 1) * b].sum(); C[i, j] = cnt[i * b:(i + 1) * b, j * b:(j + 1) * b].sum()\n'
        '    mean_b = np.where(C > 0, S / np.maximum(C, 1), 0.0)\n'
        '    before = float(np.abs(mean_b).max())\n'
        '    sm = ndimage.gaussian_filter(mean_b, 1.0)\n'
        '    corr = ndimage.zoom(sm, (H / hb, W / wb), order=1)[:H, :W]\n'
        '    out = np.where(protect, z.astype(np.float64), z.astype(np.float64) - corr)\n'
        '    return out.astype(np.float32), before\n\n\n'
        'def lake_beds(cls, lake_id, valley_lake, terminal_lake, area_km2, *keys):')
s = rep(s, '    # clamp: envelopes and lone stamps (v14 rule); no cell above cap\n'
           '    pre = int(((z > win["cap"]) & ~protect).sum())\n',
        '    # v2: conserve the climate-cell means (R82-1), then clamp: envelopes and lone stamps (v14 rule)\n'
        '    if CONSERVE:\n'
        '        z, bm_before = conserve_block_means(z, z0, protect, step)\n'
        '        rep["block64_mean_dz_max_before_conservation_m"] = round(bm_before, 2)\n'
        '    pre = int(((z > win["cap"]) & ~protect).sum())\n')
s = rep(s, 'CANDIDATES = {"C1": 0.5, "C2": 1.0, "C3": 1.6}', 'CANDIDATES = {"C1": 0.5, "C2": 1.0, "C3": 1.6}\nCONSERVE = True')
s = rep(s, '    ap.add_argument("--tag", default="v1")\n    a = ap.parse_args()\n',
        '    ap.add_argument("--tag", default="v2")\n'
        '    ap.add_argument("--no-conserve", action="store_true", help="v1 behaviour: free carve (block means fall)")\n'
        '    a = ap.parse_args()\n'
        '    global CONSERVE\n'
        '    CONSERVE = not a.no_conserve\n')
s = rep(s, '                  candidates=CANDIDATES, scales=SCALES, families=FAM.CLASS_RECIPE, partition_caps=FAM.PARTITION_DEPTH_CAP,',
        '                  candidates=CANDIDATES, scales=SCALES, families=FAM.CLASS_RECIPE, partition_caps=FAM.PARTITION_DEPTH_CAP,\n'
        '                  conserve_block_means=CONSERVE, families_module="cearoi_carve_families_v2",')
# reference tile by crop
s = rep(s, 'def ref_tile(dist_px, cls, koppen_hint=None):\n    """The dominant family\'s prime reference, native centre crop."""\n'
           '    codes, cnt = np.unique(dist_px[np.isin(cls, (4, 5, 6, 10, 11, 12))], return_counts=True)',
        'def ref_tile(dist_px, cls, koppen_hint=None, crop=None):\n    """The dominant family\'s prime reference (of the 1:1 crop when given), native centre crop."""\n'
        '    if crop is not None:\n        dist_px, cls = dist_px[crop], cls[crop]\n'
        '    codes, cnt = np.unique(dist_px[np.isin(cls, (4, 5, 6, 10, 11, 12))], return_counts=True)')
s = rep(s, '    rt, fam, rid = ref_tile(win["dist_px"], cls)', '    rt, fam, rid = ref_tile(win["dist_px"], cls, crop=crop)')
dst.write_text(s, encoding="utf-8")
print("wrote", dst.name, len(s.splitlines()), "lines")
