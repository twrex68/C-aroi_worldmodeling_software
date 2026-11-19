"""lv18 screen worker: the level-plain class screen on retained windows.

For every retained GRID.npy under evidence/lv18/fetch_r*/out/<target>/:
least-squares regional fall (m per km, azimuth), complete-1 km-window relief
(median, p90, count; complete support only, no gap filling), plane-removed RMS,
finite share. Descriptive measurements; no acceptance threshold is applied.
"""
import argparse, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

def cell_m(meta):
    a = meta['transform']
    dx, dy = abs(a[0]), abs(a[4])
    crs = meta['crs']
    if 'EPSG:4326' in crs or 'longlat' in crs or dx < 0.1:
        lat = (meta['bbox'][1] + meta['bbox'][3]) / 2.0
        return dx * 111320.0 * math.cos(math.radians(lat)), dy * 111132.0
    return dx, dy

def plane(arr, dx, dy):
    ny, nx = arr.shape
    finite = np.isfinite(arr)
    yy, xx = np.nonzero(finite)
    z = arr[yy, xx].astype(np.float64)
    if z.size > 2_000_000:
        step = z.size // 2_000_000 + 1
        yy, xx, z = yy[::step], xx[::step], z[::step]
    x = xx * dx / 1000.0; y = yy * dy / 1000.0
    A = np.column_stack([x, y, np.ones_like(x)])
    (bx, by, c), *_ = np.linalg.lstsq(A, z, rcond=None)
    fall = math.hypot(bx, by)
    azimuth = (math.degrees(math.atan2(bx, -by)) + 360.0) % 360.0  # grid-north convention, rows increase southwards
    resid = z - (A @ np.array([bx, by, c]))
    return fall, azimuth, float(np.sqrt(np.mean(resid ** 2))), float(bx), float(by)

def relief_1km(arr, dx, dy):
    bx = max(1, int(round(1000.0 / dx))); by = max(1, int(round(1000.0 / dy)))
    ny, nx = arr.shape
    my, mx = ny // by, nx // bx
    if my < 1 or mx < 1:
        return dict(complete_windows=0)
    a = arr[:my * by, :mx * bx].reshape(my, by, mx, bx)
    finite = np.isfinite(a).all(axis=(1, 3))
    hi = np.nanmax(np.where(np.isfinite(a), a, -np.inf), axis=(1, 3))
    lo = np.nanmin(np.where(np.isfinite(a), a, np.inf), axis=(1, 3))
    r = (hi - lo)[finite]
    return dict(complete_windows=int(finite.sum()),
                relief_median_m=float(np.median(r)) if r.size else None,
                relief_p90_m=float(np.percentile(r, 90)) if r.size else None,
                block_cells=[by, bx])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', required=True); ap.add_argument('--work', required=True); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    root = Path(a.root); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    rounddir = root / 'ChatGPT/world_model/evidence/lv18'
    entries = {}
    for grid in sorted(rounddir.glob('fetch_r*/out/*/GRID.npy')):
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        with grid.open('rb') as f:
            digest = hashlib.file_digest(f, 'sha256').hexdigest()
        assert digest == meta['npy_sha256'], 'Retained grid changed: %s' % grid
        arr = np.load(grid).astype(np.float64)
        dx, dy = cell_m(meta)
        fall, azimuth, rms, bx, by = plane(arr, dx, dy)
        rel = relief_1km(arr, dx, dy)
        finite = np.isfinite(arr)
        entries[meta['target']] = dict(
            grid=str(grid.relative_to(root)).replace('\\', '/'), npy_sha256=digest,
            title=meta['title'], provider=meta['provider'], native=meta['native'],
            cell_m=[round(dx, 3), round(dy, 3)], shape=meta['shape'],
            finite_share=float(finite.mean()),
            area_km2=float(finite.sum() * dx * dy / 1e6),
            height_median_m=float(np.median(arr[finite])),
            regional_fall_m_per_km=fall, fall_azimuth_deg=azimuth,
            fall_components_m_per_km=[bx, by],
            plane_removed_rms_m=rms, **rel,
            provisional_screen_fall_below_0p3=bool(fall < 0.3))
    report = dict(written_utc=datetime.now(timezone.utc).isoformat(),
                  method='Least-squares plane on finite cells (subsampled above 2M); 1 km block relief on complete blocks only; no gap filling.',
                  reference_note='Five retained tilted-plain references measure 0.9 to 4.6 m per km regional fall; the Cearoi inland plain coarse surface falls 0.06 m per km. The 0.3 m per km screen is provisional (D-40), not a registered gate.',
                  windows=entries)
    (out / 'SCREEN.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: dict(fall=round(v['regional_fall_m_per_km'], 4), relief=v.get('relief_median_m')) for k, v in entries.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
