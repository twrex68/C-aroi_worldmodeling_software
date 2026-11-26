"""Acquire the approved 65 km contexts from explicit USGS 1/3 arc-second COGs."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import tempfile
import traceback
import urllib.request
from datetime import datetime, timezone

import certifi

ca_path = Path(tempfile.gettempdir()) / 'cearoi_dp20_ca.pem'
shutil.copyfile(certifi.where(), ca_path)
os.environ.update(CURL_CA_BUNDLE=str(ca_path), GDAL_CURL_CA_BUNDLE=str(ca_path),
                  GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='0',
                  GDAL_HTTP_TIMEOUT='35', GDAL_HTTP_CONNECTTIMEOUT='10', GDAL_NUM_THREADS='1')
import numpy as np
import rasterio
from rasterio.crs import CRS
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from rasterio.warp import transform_bounds

TARGETS = {'ruby_humboldt':'D06', 'wisconsin_lakes':'D13'}
PRODUCT = 'https://www.usgs.gov/3d-elevation-program/about-3dep-products-services'


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def identity(url):
    request = urllib.request.Request(url, method='HEAD', headers={'User-Agent':'terrain-window-reader/1.0'})
    with urllib.request.urlopen(request, timeout=25) as response:
        headers = response.headers
        return dict(url=url, etag=headers['ETag'], content_length=int(headers['Content-Length']),
                    modified=headers.get('Last-Modified'), version=headers.get('x-amz-version-id'))


def fetch(root, dest, target):
    bank = TARGETS[target]
    roster = root / f'ChatGPT/world_model/evidence/ncr13/catalogue_r1/out/catalogue/{bank}/LONG_LIST.json'
    entry = next(row for row in json.loads(roster.read_bytes())['candidates'] if row['candidate_id'] == target)
    lat, lon = entry['centre_latlon']
    assert entry['study_width_km'] == 50 and entry['context_width_km'] == 65
    assert [lat,lon] == {'ruby_humboldt':[40.4,-115.3], 'wisconsin_lakes':[46,-89.5]}[target]
    crs = CRS.from_string(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
    bounds = (-32500,-32500,32500,32500)
    left,bottom,right,top = transform_bounds(crs,'EPSG:4326',*bounds,densify_pts=41)
    transform = from_origin(-32500,32500,50,50)
    height = np.full((1300,1300), np.nan, dtype=np.float32)
    sources = []
    for north in range(math.floor(bottom)+1, math.ceil(top)+1):
        for west in range(math.floor(left), math.ceil(right)):
            tile = f'n{north:02d}w{abs(west):03d}'
            url = 'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/' + tile + '/USGS_13_' + tile + '.tif'
            info = identity(url)
            assert info['etag'] and info['content_length'] > 1000
            sources.append(info)
            save(dest/'SOURCES.json',sources)
            with rasterio.Env(GDAL_HTTP_HEADERS='If-Match: '+info['etag']), rasterio.open('/vsicurl/'+url) as src:
                assert src.count == 1 and src.dtypes[0] == 'float32' and src.crs.is_geographic
                assert all(abs(abs(value)*3600-1/3) < .0001 for value in src.res)
                info.update(tile=tile, crs=src.crs.to_string(), bounds=list(src.bounds), resolution=list(src.res),
                            nodata=src.nodata, scale=src.scales[0], offset=src.offsets[0], tags=src.tags(1),
                            units=src.units[0], raster_tags=src.tags())
                assert src.scales[0] == 1 and src.offsets[0] == 0
                with WarpedVRT(src, crs=crs, transform=transform, width=1300, height=1300,
                               resampling=Resampling.average, nodata=-9999, dtype='float32') as view:
                    values = view.read(1,masked=True).filled(np.nan)
                use = ~np.isfinite(height) & np.isfinite(values)
                height[use] = values[use]
                info['assigned_cells'] = int(use.sum())
            assert identity(url)['etag'] == info['etag']
            save(dest/'SOURCES.json', sources)
    assert np.isfinite(height).all(), 'Incomplete geographic coverage'
    with rasterio.open(dest/'CONTEXT_50M.tif','w',driver='GTiff',height=1300,width=1300,count=1,
                       crs=crs,transform=transform,dtype='float32',nodata=-9999,compress='deflate',
                       predictor=3,tiled=True,blockxsize=256,blockysize=256) as ds:
        ds.write(height,1)
        ds.set_band_unit(1,'m')
    report = dict(bank=bank,target=target,provider='USGS 3DEP seamless bare-earth DEM',product=PRODUCT,
                  licence='USGS public domain',surface='bare-earth DEM, hydroflattened water possible',
                  vertical_datum='CONUS 3DEP seamless product nominal NAVD88; per-survey local error unverified',
                  native_sampling='1/3 arc-second',comparison_spacing_m=50,study_width_km=50,context_width_km=65,
                  center_latlon=[lat,lon],roster_sha256=hashlib.sha256(roster.read_bytes()).hexdigest(),
                  timestamp_utc=datetime.now(timezone.utc).isoformat(),context_bounds_m=bounds,
                  study_bounds_m=[-25000,-25000,25000,25000],cells=height.size,tiles=len(sources),
                  full_numeric_coverage=True,range_m=[float(height.min()),float(height.max())],
                  sha256=hashlib.sha256((dest/'CONTEXT_50M.tif').read_bytes()).hexdigest(),
                  resampling='Area-average per source onto AEQD, first valid source in south-to-north, west-to-east order; COG overviews may participate.',
                  source_qualification=False,scientific_acceptance=False,
                  open_roles='D06 geological fault/range/basin roles; D13 independent water and dry-core exclusions.')
    save(dest/'READBACK.json',report)
    return report


if __name__ == '__main__':
    p=argparse.ArgumentParser()
    for key in ('root','out','work'):
        p.add_argument('--'+key,required=True,type=Path)
    args=p.parse_args()
    args.out.mkdir()
    args.work.mkdir()
    summary={}
    for target in os.environ['CEAROI_DP20_TARGETS'].split(','):
        folder=args.out/target
        folder.mkdir()
        try:
            summary[target]=fetch(args.root,folder,target)
        except Exception:
            error=traceback.format_exc()
            (folder/'FAILURE.txt').write_text(error,encoding='utf-8')
            summary[target]=dict(error=error.splitlines()[-1])
        save(args.out/'FETCH.json',summary)
    raise SystemExit(int(any('error' in row for row in summary.values())))
