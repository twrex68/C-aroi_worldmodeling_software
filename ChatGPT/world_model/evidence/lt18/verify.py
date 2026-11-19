"""lt18 verify worker: independent recheck of the provisional target report.

Recomputes the 50 m lattice slope percentiles with its own bilinear sampler
(no scipy) for every confirmed window and compares; rechecks grid hashes
against lv18's screen; bounds every HI in [0, 1] and every relief at or
above 0; checks the envelope arithmetic from the per-window values.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def bilinear(arr, yy, xx):
    y0 = np.floor(yy).astype(int); x0 = np.floor(xx).astype(int)
    fy = yy - y0; fx = xx - x0
    a = arr[y0, x0]; b = arr[y0, x0 + 1]; c = arr[y0 + 1, x0]; d = arr[y0 + 1, x0 + 1]
    return a * (1 - fy) * (1 - fx) + b * (1 - fy) * fx + c * fy * (1 - fx) + d * fy * fx

def slope_check(arr, dy_m, dx_mid):
    ny, nx = arr.shape
    ry, rx = 50.0 / dy_m, 50.0 / dx_mid
    gy = np.arange(1.0, (ny - 1) - ry, ry)
    gx = np.arange(1.0, (nx - 1) - rx, rx)
    YY, XX = np.meshgrid(gy, gx, indexing='ij')
    filled = np.where(np.isfinite(arr), arr, np.nan)
    lat = bilinear(filled, YY, XX)
    dzy = (lat[2:, 1:-1] - lat[:-2, 1:-1]) / 100.0
    dzx = (lat[1:-1, 2:] - lat[1:-1, :-2]) / 100.0
    s = np.degrees(np.arctan(np.hypot(dzx, dzy)))
    s = s[np.isfinite(s)]
    return float(np.median(s)), float(np.percentile(s, 90))

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    targets = json.loads((root / 'ChatGPT/world_model/evidence/lt18/measure_r1/out/TARGETS.json').read_text(encoding='utf-8-sig'))
    screen = json.loads((root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    checks, ok = [], True
    for t, v in targets['confirmed_windows'].items():
        grid = root / v['grid']
        good = sha(grid) == v['npy_sha256'] == screen[t]['npy_sha256']
        checks.append(dict(check='grid_sha', target=t, passed=good)); ok &= good
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        arr = np.load(grid).astype(np.float64)
        aT = meta['transform']; dax, day = abs(aT[0]), abs(aT[4])
        if 'EPSG:4326' in meta['crs'] or dax < 0.1:
            lat_rows = aT[5] + aT[4] * (np.arange(arr.shape[0]) + 0.5)
            dy = day * 111132.0
            dx_mid = float(np.median(dax * 111320.0 * np.cos(np.radians(lat_rows))))
        else:
            dy, dx_mid = day, dax
        p50, p90 = slope_check(arr, dy, dx_mid)
        good = abs(p50 - v['slope_p50_deg']) <= 1e-6 and abs(p90 - v['slope_p90_deg']) <= 1e-6
        checks.append(dict(check='slope_50m', target=t, screen=[v['slope_p50_deg'], v['slope_p90_deg']],
                           independent=[p50, p90], passed=good)); ok &= good
        his = v['hi_raw_p10_p50_p90'] + v['hi_plane_removed_p10_p50_p90']
        rel = v['relief_raw_p10_p50_p90_m'] + v['relief_plane_removed_p10_p50_p90_m']
        good = all(0.0 <= x <= 1.0 for x in his) and all(x >= 0.0 for x in rel)
        checks.append(dict(check='bounds', target=t, passed=good)); ok &= good
    env = targets['envelope_all_seven']
    for key, pick in (('slope_p50_deg', 'slope_p50_deg'), ('slope_p90_deg', 'slope_p90_deg')):
        vals = [v[pick] for v in targets['confirmed_windows'].values()]
        good = math.isclose(env[key]['min'], min(vals)) and math.isclose(env[key]['max'], max(vals))
        checks.append(dict(check='envelope', key=key, passed=good)); ok &= good
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=bool(ok), checks=checks)
    (a.out / 'VERIFY.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=bool(ok), checks=len(checks))))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
