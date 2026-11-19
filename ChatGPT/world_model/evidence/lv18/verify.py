"""lv18 verify worker: independent recheck of the class screen and layout.

Recomputes the regional fall by accumulated normal equations on ALL finite
cells (screen.py subsamples above 2M, so the fall comparison carries a stated
tolerance) and the complete-1 km relief by an independent block loop (exact
definition match). Checks every retained grid hash, the screen's recorded
hashes and the counted layout's hash.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def cell_m(meta):
    a = meta['transform']; dx, dy = abs(a[0]), abs(a[4])
    if 'EPSG:4326' in meta['crs'] or dx < 0.1:
        lat = (meta['bbox'][1] + meta['bbox'][3]) / 2.0
        return dx * 111320.0 * math.cos(math.radians(lat)), dy * 111132.0
    return dx, dy

def fall_full(arr, dx, dy):
    ny, nx = arr.shape
    finite = np.isfinite(arr)
    xs = (np.arange(nx) * dx / 1000.0)
    ys = (np.arange(ny) * dy / 1000.0)
    W = finite.astype(np.float64)
    z = np.where(finite, arr, 0.0).astype(np.float64)
    n = W.sum()
    sx = float((W.sum(axis=0) * xs).sum()); sy = float((W.sum(axis=1) * ys).sum())
    sxx = float((W.sum(axis=0) * xs * xs).sum()); syy = float((W.sum(axis=1) * ys * ys).sum())
    sxy = float((W * np.outer(np.ones(ny), xs) * ys[:, None]).sum())
    sz = float(z.sum()); sxz = float((z.sum(axis=0) * xs).sum()); syz = float((z.sum(axis=1) * ys).sum())
    A = np.array([[sxx, sxy, sx], [sxy, syy, sy], [sx, sy, n]])
    b = np.array([sxz, syz, sz])
    bx, by, c = np.linalg.solve(A, b)
    return math.hypot(bx, by)

def relief_loop(arr, dx, dy):
    bx = max(1, int(round(1000.0 / dx))); by = max(1, int(round(1000.0 / dy)))
    ny, nx = arr.shape
    vals = []
    for iy in range(ny // by):
        for ix in range(nx // bx):
            blk = arr[iy * by:(iy + 1) * by, ix * bx:(ix + 1) * bx]
            if np.isfinite(blk).all():
                vals.append(float(blk.max() - blk.min()))
    return len(vals), (float(np.median(vals)) if vals else None)

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    root = Path(a.root); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rounddir = root / 'ChatGPT/world_model/evidence/lv18'
    screen = json.loads((rounddir / 'screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))
    render = json.loads((rounddir / 'render_r2/out/RENDER.json').read_text(encoding='utf-8-sig'))
    checks, ok = [], True
    img = rounddir / 'render_r2/out/REVIEW.png'
    good = sha(img) == render['image_sha256']
    checks.append(dict(check='layout_sha', passed=good)); ok &= good
    for t, w in screen['windows'].items():
        grid = root / w['grid']
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        digest = sha(grid)
        good = digest == w['npy_sha256'] == meta['npy_sha256']
        checks.append(dict(check='grid_sha', target=t, passed=good)); ok &= good
        arr = np.load(grid).astype(np.float64)
        dx, dy = cell_m(meta)
        good = abs(dx - w['cell_m'][0]) < 0.01 and abs(dy - w['cell_m'][1]) < 0.01
        checks.append(dict(check='cell_m', target=t, passed=good)); ok &= good
        f2 = fall_full(arr, dx, dy)
        tol = max(0.002, 0.005 * w['regional_fall_m_per_km'])
        good = abs(f2 - w['regional_fall_m_per_km']) <= tol
        checks.append(dict(check='regional_fall', target=t, screen=w['regional_fall_m_per_km'],
                           independent=f2, tolerance=tol, passed=good)); ok &= good
        n2, med2 = relief_loop(arr, dx, dy)
        good = n2 == w.get('complete_windows') and (
            (med2 is None and w.get('relief_median_m') is None) or
            (med2 is not None and w.get('relief_median_m') is not None and abs(med2 - w['relief_median_m']) <= 1e-6))
        checks.append(dict(check='relief_1km', target=t, screen=[w.get('complete_windows'), w.get('relief_median_m')],
                           independent=[n2, med2], passed=good)); ok &= good
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=bool(ok), checks=checks,
                  note='Fall tolerance covers the screen subsample above 2M cells; relief definition matches exactly.')
    (out / 'VERIFY.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=bool(ok), checks=len(checks))))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
