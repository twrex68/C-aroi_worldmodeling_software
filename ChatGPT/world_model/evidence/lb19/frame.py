"""lb19 frame worker: project the four bare-earth windows to house frames.

Each confirmed bare-earth window (us_redriver, us_delta, us_florida,
ca_agassiz) becomes a north-up square-cell frame on a local azimuthal
equidistant projection centred on its window, 10 m spacing, matching the A1
bank's frame convention. Mask-aware resampling: ineligible source cells are
set to NaN BEFORE bilinear warping, so every eligible frame cell has only
eligible contributors (the reference-use mask rule); eligibility on the frame
is exactly the finite set. Retains FRAME.npz (height_m float32, eligible) and
FRAME.json lineage per window. No source value is invented; the DSM trio is
not framed: the reference-use contract requires ground-model lineage.
"""
import argparse, hashlib, json, math, os, shutil, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path

import certifi
_ca = Path(tempfile.gettempdir()) / 'cearoi_lv18_cacert.pem'
if not _ca.exists():
    shutil.copyfile(certifi.where(), _ca)
os.environ['CURL_CA_BUNDLE'] = str(_ca)
os.environ['GDAL_CURL_CA_BUNDLE'] = str(_ca)
import numpy as np
import rasterio
from rasterio.warp import reproject, transform_bounds, Resampling
from affine import Affine

TARGETS = ['us_redriver', 'us_delta', 'us_florida', 'ca_agassiz']
EXCLUDE = (50, 70, 80, 90, 95)
SPACING = 10.0
MARGIN_M = 120.0

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    root = a.root
    screen = json.loads((root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    spec = json.loads((root / 'ChatGPT/world_model/evidence/lv18/WINDOWS.json').read_text(encoding='utf-8-sig'))['targets']
    masks = json.loads((root / 'ChatGPT/world_model/evidence/lq18/mask_r1/out/MASKS.json').read_text(encoding='utf-8-sig'))['windows']
    results = {}
    for t in TARGETS:
        w = screen[t]; v = masks[t]
        grid = root / w['grid']
        meta = json.loads((grid.parent / 'GRID.json').read_text(encoding='utf-8-sig'))
        assert sha(grid) == w['npy_sha256'] == v['dem_sha256']
        lc_path = root / 'ChatGPT/world_model/evidence/lq18/fetch_r1/out' / t / 'LC.npy'
        assert sha(lc_path) == v['lc_sha256']
        arr = np.load(grid).astype(np.float64)
        lc = np.load(lc_path)
        eligible = np.isfinite(arr) & (lc > 0) & ~np.isin(lc, EXCLUDE)
        src = np.where(eligible, arr, np.nan).astype(np.float32)
        src_transform = Affine(*meta['transform'])
        src_crs = meta['crs']
        bbox = spec[t]['bbox']
        lon0, lat0 = (bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0
        dst_crs = ('+proj=aeqd +lat_0=%.8f +lon_0=%.8f +x_0=0 +y_0=0 '
                   '+datum=WGS84 +units=m +no_defs' % (lat0, lon0))
        bx = transform_bounds(src_crs, dst_crs, *rasterio.transform.array_bounds(
            arr.shape[0], arr.shape[1], src_transform), densify_pts=21)
        x0 = math.ceil((bx[0] + MARGIN_M) / SPACING) * SPACING
        y1 = math.floor((bx[3] - MARGIN_M) / SPACING) * SPACING
        nx = int((math.floor((bx[2] - MARGIN_M) / SPACING) * SPACING - x0) / SPACING)
        ny = int((y1 - math.ceil((bx[1] + MARGIN_M) / SPACING) * SPACING) / SPACING)
        assert nx > 100 and ny > 100
        dst_transform = Affine(SPACING, 0.0, x0, 0.0, -SPACING, y1)
        dst = np.full((ny, nx), np.nan, dtype=np.float32)
        reproject(source=src, destination=dst, src_transform=src_transform, src_crs=src_crs,
                  dst_transform=dst_transform, dst_crs=dst_crs,
                  src_nodata=np.nan, dst_nodata=np.nan, resampling=Resampling.bilinear)
        elig = np.isfinite(dst)
        assert elig.any()
        tdir = a.out / t; tdir.mkdir(parents=True, exist_ok=True)
        npz = tdir / 'FRAME.npz'
        np.savez_compressed(npz, height_m=dst, eligible=elig)
        info = dict(target=t, title=w['title'],
                    schema='level-plain-frame-v1',
                    crs=dst_crs, transform=[SPACING, 0.0, x0, 0.0, -SPACING, y1, 0.0, 0.0, 1.0],
                    shape=[ny, nx], spacing_m=SPACING,
                    eligible_cells=int(elig.sum()),
                    area_km2=float(elig.sum()) * SPACING * SPACING / 1e6,
                    height_min_m=float(np.nanmin(dst)), height_max_m=float(np.nanmax(dst)),
                    resampling='mask-aware bilinear: ineligible source cells NaN before warp; eligible = finite',
                    source=dict(grid=w['grid'], grid_sha256=w['npy_sha256'],
                                landcover_sha256=v['lc_sha256'],
                                native=spec[t]['native'], provider=spec[t]['provider'],
                                licence=spec[t]['licence'], datum=spec[t]['datum'],
                                excluded_classes=list(EXCLUDE)),
                    frame_sha256=sha(npz),
                    written_utc=datetime.now(timezone.utc).isoformat())
        (tdir / 'FRAME.json').write_text(json.dumps(info, indent=2) + '\n', encoding='utf-8')
        results[t] = dict(status='FRAMED', shape=[ny, nx], eligible_share=float(elig.mean()),
                          area_km2=info['area_km2'])
    (a.out / 'FRAMES.json').write_text(json.dumps(dict(
        written_utc=datetime.now(timezone.utc).isoformat(), targets=results,
        dsm_not_framed=['eu_alfold', 'sa_pampas', 'au_riverine'],
        dsm_reason='reference-use contract requires DTM lineage; screen-grade DSM windows stay descriptive (lt18)'), indent=2) + '\n', encoding='utf-8')
    print(json.dumps(results))
    return 0

if __name__ == '__main__':
    sys.exit(main())
