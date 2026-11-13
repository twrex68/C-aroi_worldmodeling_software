"""Bounded approved D06 source window using the existing durable GIS importer."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
from urllib.parse import urlencode
import zipfile
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from pyproj import CRS, Transformer
import c1_etopo_windows_v8 as importer

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
started = time.monotonic()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
rows = read(a.root / 'ChatGPT/world_model/evidence/ncr13/catalogue_r1/out/catalogue/D06/LONG_LIST.json')['candidates']
c = next(x for x in rows if x['candidate_id'] == 'ruby_humboldt')
assert c['centre_latlon'] == [40.4, -115.3] and c['study_width_km'] == 50 and c['context_width_km'] == 65
assert read(Path(__file__).with_name('APPROVAL.json'))['resource_increase'] == 0
service = 'https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer'
crs = CRS.from_proj4('+proj=aeqd +lat_0=40.4 +lon_0=-115.3 +datum=WGS84 +units=m')
sr = json.dumps({'wkt': crs.to_wkt(version='WKT1_ESRI')}, separators=(',', ':'))
receipts = []


def save(name, data):
    (a.out / name).write_text(json.dumps(data, indent=2), encoding='utf-8')


def fetch(name, url, max_bytes):
    remaining = int(160 - (time.monotonic() - started))
    if remaining < 40:
        raise TimeoutError('No request reserve remains')
    catalog = a.out / (name + '_request.json')
    catalog.write_text(json.dumps(dict(purpose='raw-gis-discovery', max_download_bytes=max_bytes,
        max_asset_bytes=max_bytes, assets=[dict(id=name, url=url)])), encoding='utf-8')
    dest = a.out / name
    previous = sys.argv
    try:
        sys.argv = ['c1_etopo_windows_v8.py', '--raw-gis-catalog', str(catalog), '--out', str(dest),
                    '--budget-seconds', str(min(70, remaining)), '--raw-response-evidence']
        with (a.out / (name + '_log.txt')).open('w', encoding='utf-8') as log:
            with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
                importer.acquire_raw_gis()
    finally:
        sys.argv = previous
    m = read(dest / 'manifest.json')
    assert m['download_complete'] and len(m['assets']) == 1
    with zipfile.ZipFile(dest / 'raw_gis_assets.zip') as bundle:
        raw = bundle.read(m['assets'][0]['member'])
    assert hashlib.sha256(raw).hexdigest() == m['assets'][0]['sha256']
    receipts.append(dict(name=name, bytes=len(raw), sha256=m['assets'][0]['sha256']))
    return raw


try:
    geographic_bounds = Transformer.from_crs(crs, 4326, always_xy=True).transform_bounds(-32500, -32500, 32500, 32500, densify_pts=32)
    query = dict(geometry=','.join(map(str, geographic_bounds)), geometryType='esriGeometryEnvelope', inSR='4326',
        spatialRel='esriSpatialRelIntersects', where='Category=1 AND DEM_Type=1', outFields='*', returnGeometry='true', outSR='4326', f='json')
    metadata = json.loads(fetch('catalogue', service + '/query?' + urlencode(query), 8_000_000))
    assert not metadata.get('error') and not metadata.get('exceededTransferLimit')
    selected = [f for f in metadata['features'] if f['attributes'].get('DEM_Type') == 1
                and '/13/TIFF/' in str(f['attributes'].get('URL', ''))]
    assert selected and len(selected) <= 20, 'Explicit 1/3 arc-second bare-earth sources required'
    ids = sorted(f['attributes']['OBJECTID'] for f in selected)
    save('SOURCE_ITEMS.json', dict(candidate=c['candidate_id'], provider='USGS 3DEP', selected=selected,
        study_crs_wkt=crs.to_wkt(), study_bounds=[-25000, -25000, 25000, 25000],
        context_bounds=[-32500, -32500, 32500, 32500], source_item_count=len(ids),
        surface_type='Bare-earth DEM product', source_native_support='1/3 arc-second, not a 50 m native measurement',
        qualification=False, use='relative landform comparison after exclusions and uncertainty checks'))
    rule = dict(mosaicMethod='esriMosaicLockRaster', lockRasterIds=ids, mosaicOperation='MT_FIRST')
    export = dict(bbox='-32500,-32500,32500,32500', bboxSR=sr, imageSR=sr, size='1300,1300',
        format='tiff', pixelType='F32', noData='-9999', noDataInterpretation='esriNoDataMatchAny',
        interpolation='RSP_BilinearInterpolation', mosaicRule=json.dumps(rule, separators=(',', ':')),
        renderingRule='{"rasterFunction":"None"}', f='image')
    raw = fetch('height', service + '/exportImage?' + urlencode(export), 24_000_000)
    # Keep the exact raw response in its archive; no duplicate native or export copy.
    with MemoryFile(raw) as mem, mem.open() as ds:
        z = ds.read(1)
        good = (ds.read_masks(1) != 0) & np.isfinite(z) & (z != -9999)
        assert ds.count == 1 and ds.dtypes == ('float32',) and ds.shape == (1300, 1300)
        assert ds.crs == rasterio.crs.CRS.from_wkt(crs.to_wkt())
        assert ds.res == (50, 50) and tuple(ds.bounds) == (-32500, -32500, 32500, 32500)
        assert good.all() and 500 < float(z.min()) < float(z.max()) < 5000
        save('READBACK.json', dict(candidate=c['candidate_id'], status='NUMERIC_CONTEXT_RETAINED_NOT_QUALIFIED',
            source_items='SOURCE_ITEMS.json', raw_archive='height/raw_gis_assets.zip',
            raw_sha256=hashlib.sha256(raw).hexdigest(), shape=list(z.shape), spacing_m=50,
            crs_wkt=ds.crs.to_wkt(), transform=list(ds.transform),
            numeric_cells=int(good.sum()), height_min_m=float(z.min()), height_max_m=float(z.max()),
            study_numeric_cells=int(good[150:1150, 150:1150].sum()), study_gross_projected_km2=2500,
            source_absolute_error_m=None, eligible_area_km2=None, qualified=False,
            limitations=['Server bilinear resampling recorded; no claim of native 50 m detail or qualified area averaging.',
                'Ground, wetland/water, mines, agriculture, vegetation and glacial landforms still need dated imagery and separate role masks.',
                'Regional extension evidence does not establish two complete repeated range/basin cycles inside this exact window.',
                'No source admission, calibrated weights, generation or visual layout.']))
    save('RESULT.json', dict(passed=True, receipts=receipts, download_bytes=sum(x['bytes'] for x in receipts),
        seconds=time.monotonic() - started, layouts=0, terrain_attempts=0, qualified=False))
except BaseException as exc:
    save('RESULT.json', dict(passed=False, error=f'{type(exc).__name__}: {exc}', receipts=receipts,
        seconds=time.monotonic() - started, qualified=False))
    (a.out / 'ERROR.txt').write_text(traceback.format_exc(), encoding='utf-8')
    raise
