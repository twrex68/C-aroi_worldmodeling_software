"""Retain bounded imagery and mapped geology, without admitting source area."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode, urljoin, urlparse
from c1_etopo_windows_v11 import verified_windows_response

ap = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    ap.add_argument('--' + k, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
base = a.root / 'ChatGPT/world_model/evidence/sq13/metadata_r1/out'
meta = read(base / 'REPORT.json')
start = time.monotonic()
report = dict(status='IN_PROGRESS', responses=[], new_layouts=0, terrain_attempts=0, qualified=False)


def save():
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


def fetch(ident, url, seconds=8, cap=8_000_000, binary=False):
    row = dict(id=ident, url=url)
    report['responses'].append(row)
    if time.monotonic() - start + seconds + 3 > 96:
        row['status'] = 'NOT_ATTEMPTED_TIME_RESERVE'
        save()
        return None
    try:
        with verified_windows_response(url, cap, a.out / ident, request_seconds=seconds):
            pass
        p = a.out / ident / 'response.bin'
        value = p if binary else read(p)
        if not binary:
            assert not value.get('error'), value.get('error')
            (a.out / (ident + '.json')).write_text(json.dumps(value, indent=2), encoding='utf-8')
        row.update(status='RETAINED', path=p.relative_to(a.root).as_posix(), sha256=sha(p), bytes=p.stat().st_size)
        save()
        return value
    except Exception as exc:
        row.update(status='FAILED', failure=f'{type(exc).__name__}: {exc}')
        save()
        return None


naip = 'https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
ids = read(base / 'flat_tops_image_ids.json')['objectIds']
features = []
for offset in range(0, len(ids), 40):
    wanted = ids[offset:offset+40]
    q = dict(f='json', objectIds=','.join(map(str, wanted)), outFields='*', returnGeometry='true', outSR=4326)
    data = fetch(f'flat_tops_catalogue_{offset}', naip + '/query?' + urlencode(q))
    if data is None:
        break
    assert not data.get('exceededTransferLimit')
    assert {f['attributes']['OBJECTID'] for f in data['features']} == set(wanted)
    features.extend(data['features'])
report['flat_tops_catalogue_complete'] = len(features) == len(ids)
if report['flat_tops_catalogue_complete']:
    year = max(f['attributes']['Year'] for f in features)
    selected = [f for f in features if f['attributes']['Year'] == year]
    locked = sorted(f['attributes']['OBJECTID'] for f in selected)
    dates = sorted({f['attributes']['acquisition_date'] for f in selected})
    bounds = meta['sources'][1]['study_bounds']['3857']
    report['flat_tops_selection'] = dict(year=year, object_ids=locked, acquisition_epoch_ms=dates,
        acquisition_dates_utc=[datetime.fromtimestamp(d/1000, timezone.utc).isoformat() if d else None for d in dates],
        spatial_completeness_not_yet_proven=True)
    q = dict(f='json', bbox=','.join(map(str,bounds)), bboxSR=3857, imageSR=3857, size='2048,2048',
        format='png32', interpolation='RSP_BilinearInterpolation',
        mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster', lockRasterIds=locked, mosaicOperation='MT_FIRST')),
        renderingRule=json.dumps(dict(rasterFunction='NaturalColor')))
    export = fetch('flat_tops_export', naip + '/exportImage?' + urlencode(q), seconds=12)
    if export:
        e = export['extent']
        assert e['spatialReference'].get('latestWkid', e['spatialReference'].get('wkid')) == 3857
        actual = [e[k] for k in ('xmin','ymin','xmax','ymax')]
        assert max(abs(x-y) for x,y in zip(bounds,actual)) < 100, 'Unexpected export extent'
        href = export['href']
        assert urlparse(href).scheme == 'https' and urlparse(href).hostname == urlparse(naip).hostname
        raw = fetch('flat_tops_image', href, seconds=12, cap=25_000_000, binary=True)
        if raw:
            # Preserve the provider response, with no rendering/composition.
            target = a.out / 'flat_tops_naip.png'
            raw.rename(target)
            report['responses'][-1]['path'] = target.relative_to(a.root).as_posix()
            report['flat_tops_image'] = dict(path=target.relative_to(a.root).as_posix(), sha256=sha(target), extent=export['extent'], width=export['width'], height=export['height'], overview_only=True)
collection = read(base / 'canterbury_2024_collection.json')
url = next(r['url'] for r in meta['responses'] if r['id'] == 'canterbury_2024_collection')
asset = collection['assets']['capture_area']
capture = fetch('canterbury_2024_capture', urljoin(url, asset['href']))
if capture:
    p = a.out / 'canterbury_2024_capture/response.bin'
    assert '1220' + sha(p) == asset['file:checksum']
    report['canterbury_capture'] = dict(checksum_verified=True, simplified=True, excludes_source_nodata=True,
        temporal_interval=collection['extent']['temporal']['interval'], not_exact_pixel_coverage=True)
gns = 'https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer'
service = fetch('canterbury_geology_service', gns + '?f=json')
if service:
    candidates = [l for l in service['layers'] if 'geological_units' in l['name'].lower()]
    assert len(candidates) == 1, candidates
    layer = candidates[0]
    endpoint = gns + '/' + str(layer['id'])
    schema = fetch('canterbury_geology_layer', endpoint + '?f=json')
    q = dict(f='json', where='1=1', geometry=','.join(map(str,meta['sources'][2]['study_bounds']['2193'])),
        geometryType='esriGeometryEnvelope', inSR=2193, spatialRel='esriSpatialRelIntersects', outSR=2193,
        outFields='*', returnGeometry='true')
    data = fetch('canterbury_geology', endpoint + '/query?' + urlencode(q), seconds=12, cap=16_000_000)
    if data:
        assert not data.get('exceededTransferLimit'), 'Incomplete geology query must not become role evidence'
        report['canterbury_geology_count'] = len(data['features'])
        report['canterbury_geology_query_complete'] = True
report.update(status='SOURCE_SCREEN_RETAINED_NOT_QUALIFIED', seconds=time.monotonic()-start)
save()
