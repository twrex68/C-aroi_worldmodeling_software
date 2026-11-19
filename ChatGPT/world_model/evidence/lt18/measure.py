"""lt18 measure worker: provisional level-plain class descriptors at 50 m.

Seven confirmed windows (D-43) from retained lv18 grids. Per window: the
verified local hypsometric comparator (1 km complete windows, 50 m samples,
raw and plane-removed), and 50 m lattice slope percentiles by bilinear
sampling. Descriptive provisional targets; referee-identical Hurst and the
registered-range binding are left to the qualification round. No gap filling,
no source change, no gate change.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from scipy import ndimage

from world_model import district_descriptors as dd

CONFIRMED = ['us_redriver', 'us_delta', 'us_florida', 'ca_agassiz', 'sa_pampas', 'eu_alfold', 'au_riverine']
EXCLUDED_TILTED = ['us_llano', 'eu_po']

# Context constants, copied from retained records for side-by-side reading:
# attempt 23 plain referee values (rl17 handoff) and the four registered
# rolling-plain ranges (unchanged since ri16). Copies for display only.
CONTEXT = dict(
    attempt23_plain=dict(slope_p50_deg=1.796041, slope_p90_deg=3.519769, relief_1km_m=26.400130, hurst=0.587748,
                         raw_hi_median=0.464436, plane_removed_hi_median=0.484743),
    inland_coarse_fall_m_per_km=0.06,
    registered_rolling_plain_ranges=dict(slope_p50_deg=[1.085242, 3.507171], slope_p90_deg=[3.065854, 9.332333],
                                         relief_1km_m=[18.784897, 54.0], hurst=[0.421064, 0.729895]))

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def spacing_for(meta):
    a = meta['transform']
    dax, day = abs(a[0]), abs(a[4])
    ny = meta['shape'][0]
    if 'EPSG:4326' in meta['crs'] or dax < 0.1:
        lat_rows = a[5] + a[4] * (np.arange(ny) + 0.5)
        dy = day * 111132.0
        dx_rows = dax * 111320.0 * np.cos(np.radians(lat_rows))
        return dy, dx_rows
    return day, np.full(ny, dax)

def slope_50m(arr, dy_m, dx_mid):
    ny, nx = arr.shape
    ry, rx = 50.0 / dy_m, 50.0 / dx_mid
    gy = np.arange(1.0, (ny - 1) - ry, ry)
    gx = np.arange(1.0, (nx - 1) - rx, rx)
    YY, XX = np.meshgrid(gy, gx, indexing='ij')
    filled = np.where(np.isfinite(arr), arr, np.nan)
    lat = ndimage.map_coordinates(filled, [YY.ravel(), XX.ravel()], order=1, mode='nearest').reshape(YY.shape)
    dzy = (lat[2:, 1:-1] - lat[:-2, 1:-1]) / 100.0
    dzx = (lat[1:-1, 2:] - lat[1:-1, :-2]) / 100.0
    s = np.degrees(np.arctan(np.hypot(dzx, dzy)))
    s = s[np.isfinite(s)]
    return dict(samples=int(s.size), slope_p50_deg=float(np.median(s)), slope_p90_deg=float(np.percentile(s, 90)))

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    rounddir = a.root / 'ChatGPT/world_model/evidence/lv18'
    screen = json.loads((rounddir / 'screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    per = {}
    for t in CONFIRMED:
        w = screen[t]
        grid = a.root / w['grid']
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        digest = sha(grid)
        assert digest == w['npy_sha256'], t
        arr = np.load(grid).astype(np.float64)
        dy, dx_rows = spacing_for(meta)
        eligible = np.isfinite(arr)
        height = np.where(eligible, arr, 0.0)
        hyp = dd.hypsometric_comparison(height, eligible, (dy, dx_rows))
        sl = slope_50m(arr, dy, float(np.median(dx_rows)))
        raw = hyp['summaries']['raw']['all']; pr = hyp['summaries']['plane_removed']['all']
        per[t] = dict(grid=w['grid'], npy_sha256=digest, title=w['title'],
                      dsm_screen_grade=t in ('eu_alfold', 'sa_pampas', 'au_riverine'),
                      cell_m=w['cell_m'], regional_fall_m_per_km=w['regional_fall_m_per_km'],
                      complete_windows=hyp['complete_windows'],
                      relief_raw_p10_p50_p90_m=raw['relief_p10_p50_p90_m'],
                      hi_raw_p10_p50_p90=raw['hi_p10_p50_p90'],
                      relief_plane_removed_p10_p50_p90_m=pr['relief_p10_p50_p90_m'],
                      hi_plane_removed_p10_p50_p90=pr['hi_p10_p50_p90'],
                      plane_slope_p10_p50_p90_m_per_km=hyp['plane_slope_p10_p50_p90_m_per_km'],
                      **sl)
    env = {}
    for key, pick in (('regional_fall_m_per_km', lambda v: v['regional_fall_m_per_km']),
                      ('slope_p50_deg', lambda v: v['slope_p50_deg']),
                      ('slope_p90_deg', lambda v: v['slope_p90_deg']),
                      ('relief_1km_median_m', lambda v: v['relief_raw_p10_p50_p90_m'][1]),
                      ('hi_raw_median', lambda v: v['hi_raw_p10_p50_p90'][1]),
                      ('hi_plane_removed_median', lambda v: v['hi_plane_removed_p10_p50_p90'][1])):
        vals = [pick(v) for v in per.values()]
        env[key] = dict(min=min(vals), max=max(vals))
        env[key + '_bare_earth_only'] = dict(min=min(pick(v) for v in per.values() if not v['dsm_screen_grade']),
                                             max=max(pick(v) for v in per.values() if not v['dsm_screen_grade']))
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(),
                  schema='level-plain-provisional-targets-v1',
                  method='district_descriptors.hypsometric_comparison (1 km complete windows, 50 m samples) plus 50 m bilinear-lattice slope; provisional descriptors, not registered gates; referee Hurst left to qualification.',
                  confirmed_windows=per, excluded_tilted=EXCLUDED_TILTED,
                  envelope_all_seven=env, context=CONTEXT,
                  dsm_note='eu_alfold, sa_pampas, au_riverine are GLO-30 DSM screen-grade: canopy and buildings inflate slope/relief; bare-earth-only envelope reported beside the full one.')
    (a.out / 'TARGETS.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({t: dict(s50=round(v['slope_p50_deg'], 3), s90=round(v['slope_p90_deg'], 3),
                              rel=round(v['relief_raw_p10_p50_p90_m'][1], 2), hi=round(v['hi_raw_p10_p50_p90'][1], 3))
                      for t, v in per.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
