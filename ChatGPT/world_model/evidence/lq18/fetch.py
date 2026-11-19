"""lq18 fetch worker: dated ESA WorldCover 2021 v200 (CC BY 4.0) land cover,
reprojected onto each confirmed window's retained DEM grid (nearest).

One 3-degree WorldCover COG per window (all seven windows sit inside single
tiles). Retains LC.npy (uint8, DEM grid) and LC.json lineage per target.
No account, generic client identity, failures retained.
"""
import argparse, hashlib, json, math, os, shutil, ssl, sys, tempfile, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

import certifi
_ca = Path(tempfile.gettempdir()) / 'cearoi_lv18_cacert.pem'
assert all(ord(c) < 128 for c in str(_ca))
shutil.copyfile(certifi.where(), _ca)
os.environ['CURL_CA_BUNDLE'] = str(_ca)
os.environ['GDAL_CURL_CA_BUNDLE'] = str(_ca)
os.environ.setdefault('GDAL_DISABLE_READDIR_ON_OPEN', 'EMPTY_DIR')
import numpy as np
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import reproject, transform_bounds, Resampling
from affine import Affine

CONFIRMED = ['us_redriver', 'us_delta', 'us_florida', 'ca_agassiz', 'sa_pampas', 'eu_alfold', 'au_riverine']

def gdal_env():
    return rasterio.Env(CURL_CA_BUNDLE=str(_ca), GDAL_CURL_CA_BUNDLE=str(_ca),
                        GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR')

def wc_tile(bbox):
    lat0 = int(math.floor(bbox[1] / 3.0) * 3)
    lon0 = int(math.floor(bbox[0] / 3.0) * 3)
    return '%s%02d%s%03d' % ('N' if lat0 >= 0 else 'S', abs(lat0), 'E' if lon0 >= 0 else 'W', abs(lon0))

def main():
    ap = argparse.ArgumentParser()
    for k in ('root', 'work', 'out'):
        ap.add_argument('--' + k, type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    screen = json.loads((a.root / 'ChatGPT/world_model/evidence/lv18/screen_r1/out/SCREEN.json').read_text(encoding='utf-8-sig'))['windows']
    spec = json.loads((a.root / 'ChatGPT/world_model/evidence/lv18/WINDOWS.json').read_text(encoding='utf-8-sig'))['targets']
    results = {}
    t0 = time.monotonic()
    for t in CONFIRMED:
        tdir = a.out / t
        tdir.mkdir(parents=True, exist_ok=True)
        try:
            w = screen[t]
            bbox = spec[t]['bbox']
            meta = json.loads((a.root / Path(w['grid']).parent.as_posix() / 'GRID.json').read_text(encoding='utf-8-sig'))
            tile = wc_tile(bbox)
            url = ('https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/'
                   'ESA_WorldCover_10m_2021_v200_%s_Map.tif' % tile)
            dem_transform = Affine(*meta['transform'])
            dem_crs = meta['crs']
            dst = np.zeros(tuple(meta['shape']), dtype=np.uint8)
            with gdal_env(), rasterio.open(url) as src:
                m = 0.02
                rb = transform_bounds(dem_crs, src.crs, *rasterio.transform.array_bounds(meta['shape'][0], meta['shape'][1], dem_transform), densify_pts=21)
                win = from_bounds(rb[0] - m, rb[1] - m, rb[2] + m, rb[3] + m, transform=src.transform).round_offsets().round_lengths()
                win = win.intersection(rasterio.windows.Window(0, 0, src.width, src.height))
                wc = src.read(1, window=win)
                wt = src.window_transform(win)
                reproject(source=wc, destination=dst, src_transform=wt, src_crs=src.crs,
                          dst_transform=dem_transform, dst_crs=dem_crs,
                          resampling=Resampling.nearest, src_nodata=0, dst_nodata=0)
            np.save(tdir / 'LC.npy', dst)
            vals, counts = np.unique(dst, return_counts=True)
            lineage = dict(target=t, source=url, product='ESA WorldCover 10 m 2021 v200',
                           licence='CC BY 4.0', dated='2021', tile=tile,
                           dem_grid=w['grid'], dem_sha256=w['npy_sha256'],
                           resampling='nearest onto the DEM grid',
                           lc_sha256=hashlib.sha256((tdir / 'LC.npy').read_bytes()).hexdigest(),
                           class_counts={int(v): int(c) for v, c in zip(vals, counts)},
                           fetched_utc=datetime.now(timezone.utc).isoformat())
            (tdir / 'LC.json').write_text(json.dumps(lineage, indent=2) + '\n', encoding='utf-8')
            results[t] = dict(status='RETAINED', tile=tile, classes={int(v): int(c) for v, c in zip(vals, counts)})
        except Exception as e:
            results[t] = dict(status='FAILED', detail=repr(e)[:400])
    summary = dict(written_utc=datetime.now(timezone.utc).isoformat(), targets=results,
                   elapsed_seconds=round(time.monotonic() - t0, 3))
    (a.out / 'FETCH.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({t: r['status'] for t, r in results.items()}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
