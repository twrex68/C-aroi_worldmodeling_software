"""Bounded source-date and imagery discovery inside approved study windows.

Reuse verified_windows_response and existing readbacks. No new terrain,
source admission, exclusions or review rendering occurs here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode
import numpy as np
from pyproj import CRS, Transformer
from c1_etopo_windows_v11 import verified_windows_response

ap = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    ap.add_argument('--' + k, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
started = time.monotonic()
report = dict(status='IN_PROGRESS', sources=[], responses=[], qualified=False, new_layouts=0, terrain_attempts=0)


def save():
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


def fetch(name, url, cap=4_000_000):
    if time.monotonic() - started > 50:
        report['responses'].append(dict(id=name, url=url, status='NOT_ATTEMPTED_TIME_RESERVE'))
        save()
        return
    row = dict(id=name, url=url)
    report['responses'].append(row)
    try:
        with verified_windows_response(url, cap, a.out / name, request_seconds=10):
            pass
        p = a.out / name / 'response.bin'
        data = read(p)
        assert not data.get('error'), data.get('error')
        row.update(status='METADATA_RETAINED', path=p.relative_to(a.root).as_posix(), sha256=sha(p), bytes=p.stat().st_size)
        (a.out / (name + '.json')).write_text(json.dumps(data, indent=2), encoding='utf-8')
    except Exception as exc:
        row.update(status='FAILED', failure=f'{type(exc).__name__}: {exc}')
    save()


inventory = read(a.root / 'ChatGPT/world_model/evidence/ncr13/preflight_r1/out/RETAINED_METADATA.json')['rows']
for ident in ('western_cascades', 'flat_tops', 'canterbury_foothills'):
    r = next(x for x in inventory if x['id'] == ident)
    p = a.root / r['retained']['path']
    assert sha(p) == r['retained']['sha256']
    meta = read(p)
    lat, lon = r['centre_latlon']
    crs = CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m')
    bounds = {str(epsg): list(Transformer.from_crs(crs, epsg, always_xy=True).transform_bounds(-25000,-25000,25000,25000,densify_pts=101)) for epsg in (4326, 3857, 2193)}
    sources = []
    for s in meta['source_files']:
        attrs = s.get('catalogue_attributes', {})
        sources.append(dict(url=s['url'], contributed_cells=s.get('contributed_cells'),
            native_step_upper_m=s.get('native_step_upper_m'), effective_step_upper_m=s.get('effective_step_upper_m'),
            vertical_datum=attrs.get('VerticalDatum'), publication_date=attrs.get('pubdate'),
            catalogue_acquisition_epoch_ms=attrs.get('AcquisitionDate'), source_date_start=attrs.get('StartDate'),
            source_date_end=attrs.get('EndDate'), stac_properties=s.get('stac_properties'),
            survey_lineage=s.get('source_stac_links', [])))
    report['sources'].append(dict(id=ident, readback=r['retained']['path'], readback_sha256=sha(p),
        study_bounds=bounds, approved_study_width_km=50, sources=sources,
        qualified=False, absolute_error_m=None, datum_fusion_allowed=False))
naip = 'https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
fetch('naip_service', naip + '?f=json')
for r in report['sources'][:2]:
    query = dict(f='json', geometry=','.join(map(str,r['study_bounds']['4326'])), geometryType='esriGeometryEnvelope',
        inSR=4326, spatialRel='esriSpatialRelIntersects', where='Category=1', returnIdsOnly='true')
    fetch(r['id'] + '_image_ids', naip + '/query?' + urlencode(query))
fetch('canterbury_2024_collection', 'https://nz-imagery.s3.ap-southeast-2.amazonaws.com/canterbury/canterbury_2024_0.2m/rgb/2193/collection.json', 8_000_000)
fetch('canterbury_service', 'https://gisimagery.ecan.govt.nz/arcgis/rest/services/Imagery/Latest_Imagery_1000/MapServer?f=json')
report.update(status='METADATA_PASS_COMPLETE_NOT_QUALIFIED', seconds=time.monotonic()-started,
    missing_is_not_accepted=True, source_grids_unchanged=True)
save()
