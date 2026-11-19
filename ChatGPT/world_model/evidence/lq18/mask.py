"""lq18 mask worker: per-window exclusion masks and masked remeasurement.

Eligible = finite DEM, mapped land cover present, and not built-up (50),
snow/ice (70), open water (80), herbaceous wetland (90) or mangrove (95).
Cropland and grassland stay eligible: field-scale works (grading, ditches,
levees) are below this screen's grain and are recorded as a stated
limitation, not silently passed. For the three DSM windows a no-tree
sensitivity (also excluding class 10) is reported, since canopy sits in the
surface model. Masked regional fall and complete-eligible 1 km relief are
remeasured on the eligible population only; no gap filling.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

EXCLUDE = (50, 70, 80, 90, 95)
DSM = ('eu_alfold', 'sa_pampas', 'au_riverine')
NAMES = {10: 'tree', 20: 'shrub', 30: 'grass', 40: 'crop', 50: 'built', 60: 'bare',
         70: 'snow_ice', 80: 'water', 90: 'wetland', 95: 'mangrove', 100: 'moss'}

def cell_m(meta):
    a = meta['transform']; dx, dy = abs(a[0]), abs(a[4])
    if 'EPSG:4326' in meta['crs'] or dx < 0.1:
        lat = (meta['bbox'][1] + meta['bbox'][3]) / 2.0
        return dx * 111320.0 * math.cos(math.radians(lat)), dy * 111132.0
    return dx, dy

def plane_fall(arr, keep, dx, dy):
    yy, xx = np.nonzero(keep)
    z = arr[yy, xx].astype(np.float64)
    if z.size < 1000:
        return None
    if z.size > 2_000_000:
        step = z.size // 2_000_000 + 1
        yy, xx, z = yy[::step], xx[::step], z[::step]
    x = xx * dx / 1000.0; y = yy * dy / 1000.0
    A = np.column_stack([x, y, np.ones_like(x)])
    (bx, by, c), *_ = np.linalg.lstsq(A, z, rcond=None)
    return float(math.hypot(bx, by))

def relief_1km(arr, keep, dx, dy):
    bx = max(1, int(round(1000.0 / dx))); by = max(1, int(round(1000.0 / dy)))
    ny, nx = arr.shape
    my, mx = ny // by, nx // bx
    a = np.where(keep, arr, np.nan)[:my * by, :mx * bx].reshape(my, by, mx, bx)
    full = np.isfinite(a).all(axis=(1, 3))
    hi = np.nanmax(np.where(np.isfinite(a), a, -np.inf), axis=(1, 3))
    lo = np.nanmin(np.where(np.isfinite(a), a, np.inf), axis=(1, 3))
    r = (hi - lo)[full]
    return int(full.sum()), (float(np.median(r)) if r.size else None)

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    screen = json.loads((root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    fetch_out = root / 'ChatGPT/world_model/evidence/lq18/fetch_r1/out'
    per = {}
    for t in sorted(p.name for p in fetch_out.iterdir() if p.is_dir()):
        w = screen[t]
        lc_meta = json.loads((fetch_out / t / 'LC.json').read_text(encoding='utf-8-sig'))
        lc = np.load(fetch_out / t / 'LC.npy')
        with (fetch_out / t / 'LC.npy').open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == lc_meta['lc_sha256']
        grid = root / w['grid']
        arr = np.load(grid).astype(np.float64)
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        assert lc.shape == arr.shape
        dx, dy = cell_m(meta)
        finite = np.isfinite(arr)
        eligible = finite & (lc > 0) & ~np.isin(lc, EXCLUDE)
        tdir = a.out / t; tdir.mkdir(parents=True, exist_ok=True)
        packed = np.packbits(eligible)
        np.savez_compressed(tdir / 'ELIG.npz', packed=packed, shape=np.array(eligible.shape))
        shares = {NAMES.get(int(v), str(int(v))): round(float(c) / lc.size, 5)
                  for v, c in zip(*np.unique(lc, return_counts=True))}
        n_complete, rel_med = relief_1km(arr, eligible, dx, dy)
        entry = dict(grid=w['grid'], dem_sha256=w['npy_sha256'], lc_sha256=lc_meta['lc_sha256'],
                     elig_sha256=hashlib.sha256((tdir / 'ELIG.npz').read_bytes()).hexdigest(),
                     eligible_share=float(eligible.mean()), finite_share=float(finite.mean()),
                     class_shares=shares, excluded_classes=list(EXCLUDE),
                     raw_fall_m_per_km=w['regional_fall_m_per_km'],
                     masked_fall_m_per_km=plane_fall(arr, eligible, dx, dy),
                     masked_relief_complete_windows=n_complete,
                     masked_relief_median_m=rel_med,
                     works_limitation='Field-scale grading, ditches and levees are below this screen grain; finer works screening stays open.')
        if t in DSM:
            no_tree = eligible & (lc != 10)
            n2, r2 = relief_1km(arr, no_tree, dx, dy)
            entry.update(dsm_no_tree=dict(share=float(no_tree.mean()),
                                          fall_m_per_km=plane_fall(arr, no_tree, dx, dy),
                                          relief_complete_windows=n2, relief_median_m=r2))
        per[t] = entry
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(),
                  schema='level-plain-exclusion-masks-v1',
                  landcover='ESA WorldCover 10 m 2021 v200, CC BY 4.0, nearest on each DEM grid',
                  windows=per)
    (a.out / 'MASKS.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({t: dict(elig=round(v['eligible_share'], 3), fall=round(v['masked_fall_m_per_km'], 3),
                              rel=v['masked_relief_median_m'] and round(v['masked_relief_median_m'], 2))
                      for t, v in per.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
