"""lq18 verify worker: independent recheck of masks, masked stats and plates.

Rebuilds each eligibility mask from the retained land cover and DEM with its
own code and compares bit for bit to the stored packed mask; recounts shares;
recomputes the masked regional fall by accumulated normal equations on all
eligible cells (tolerance covers the mask job's subsampled fit); checks every
recorded hash and both plate hashes.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

EXCLUDE = (50, 70, 80, 90, 95)

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def cell_m(meta):
    a = meta['transform']; dx, dy = abs(a[0]), abs(a[4])
    if 'EPSG:4326' in meta['crs'] or dx < 0.1:
        lat = (meta['bbox'][1] + meta['bbox'][3]) / 2.0
        return dx * 111320.0 * math.cos(math.radians(lat)), dy * 111132.0
    return dx, dy

def fall_full(arr, keep, dx, dy):
    ny, nx = arr.shape
    xs = np.arange(nx) * dx / 1000.0
    ys = np.arange(ny) * dy / 1000.0
    W = keep.astype(np.float64)
    z = np.where(keep, arr, 0.0).astype(np.float64)
    n = W.sum()
    sx = float((W.sum(axis=0) * xs).sum()); sy = float((W.sum(axis=1) * ys).sum())
    sxx = float((W.sum(axis=0) * xs * xs).sum()); syy = float((W.sum(axis=1) * ys * ys).sum())
    sxy = float((W * xs[None, :] * ys[:, None]).sum())
    sz = float(z.sum()); sxz = float((z.sum(axis=0) * xs).sum()); syz = float((z.sum(axis=1) * ys).sum())
    A = np.array([[sxx, sxy, sx], [sxy, syy, sy], [sx, sy, n]]); b = np.array([sxz, syz, sz])
    bx, by, c = np.linalg.solve(A, b)
    return math.hypot(bx, by)

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    rounddir = root / 'ChatGPT/world_model/evidence/lq18'
    masks = json.loads((rounddir / 'mask_r1/out/MASKS.json').read_text(encoding='utf-8-sig'))['windows']
    checks, ok = [], True
    for j in ('render_r1', 'render_r2'):
        render = json.loads((rounddir / j / 'out/RENDER.json').read_text(encoding='utf-8-sig'))
        good = sha(rounddir / j / 'out/CONFIRM.png') == render['image_sha256']
        checks.append(dict(check='plate_sha', job=j, passed=good)); ok &= good
    for t, v in masks.items():
        grid = root / v['grid']
        lc_path = rounddir / 'fetch_r1/out' / t / 'LC.npy'
        elig_path = rounddir / 'mask_r1/out' / t / 'ELIG.npz'
        good = sha(grid) == v['dem_sha256'] and sha(lc_path) == v['lc_sha256'] and sha(elig_path) == v['elig_sha256']
        checks.append(dict(check='hashes', target=t, passed=good)); ok &= good
        arr = np.load(grid).astype(np.float64)
        lc = np.load(lc_path)
        z = np.load(elig_path)
        stored = np.unpackbits(z['packed'])[:arr.size].reshape(tuple(z['shape'])).astype(bool)
        mine = np.isfinite(arr) & (lc > 0) & ~np.isin(lc, EXCLUDE)
        good = bool((mine == stored).all())
        checks.append(dict(check='mask_bits', target=t, passed=good)); ok &= good
        good = abs(float(mine.mean()) - v['eligible_share']) < 1e-9
        checks.append(dict(check='eligible_share', target=t, passed=good)); ok &= good
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        dx, dy = cell_m(meta)
        f2 = fall_full(arr, mine, dx, dy)
        tol = max(0.002, 0.005 * v['masked_fall_m_per_km'])
        good = abs(f2 - v['masked_fall_m_per_km']) <= tol
        checks.append(dict(check='masked_fall', target=t, screen=v['masked_fall_m_per_km'],
                           independent=f2, tolerance=tol, passed=good)); ok &= good
        if 'dsm_no_tree' in v:
            nt = mine & (lc != 10)
            good = abs(float(nt.mean()) - v['dsm_no_tree']['share']) < 1e-9
            checks.append(dict(check='no_tree_share', target=t, passed=good)); ok &= good
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(), passed=bool(ok), checks=checks)
    (a.out / 'VERIFY.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(passed=bool(ok), checks=len(checks))))
    return 0 if ok else 1

if __name__ == '__main__':
    sys.exit(main())
