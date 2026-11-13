"""One diagnosed bounded follow-up: dated retained NAIP and reduced QMAP query.

The original requests timed out without response bytes. The NAIP export uses
the complete retained 2019 batch, without claiming it is the latest coverage.
The QMAP query requests fewer attributes and explicitly generalized geometry;
its 10 m simplification is additional uncertainty, not a qualified boundary.
"""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import urlencode, urlparse
from c1_etopo_windows_v11 import verified_windows_response

ap = argparse.ArgumentParser()
for k in ('root', 'work', 'out'):
    ap.add_argument('--' + k, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
round_dir = a.root / 'ChatGPT/world_model/evidence/sq13'
meta = read(round_dir / 'metadata_r1/out/REPORT.json')
report = dict(status='IN_PROGRESS', responses=[], qualified=False, new_layouts=0, terrain_attempts=0)
start = time.monotonic()


def save():
    (a.out / 'REPORT.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


def fetch(ident, url, seconds, binary=False):
    row = dict(id=ident, url=url)
    report['responses'].append(row)
    if time.monotonic() - start + seconds + 4 > 85:
        row['status'] = 'NOT_ATTEMPTED_TIME_RESERVE'
        save()
        return None
    try:
        with verified_windows_response(url, 20_000_000, a.out / ident, request_seconds=seconds):
            pass
        p = a.out / ident / 'response.bin'
        data = p if binary else read(p)
        if not binary:
            assert not data.get('error'), data.get('error')
            (a.out / (ident + '.json')).write_text(json.dumps(data, indent=2), encoding='utf-8')
        row.update(status='RETAINED', path=p.relative_to(a.root).as_posix(), sha256=sha(p), bytes=p.stat().st_size)
        save()
        return data
    except Exception as exc:
        row.update(status='FAILED', failure=f'{type(exc).__name__}: {exc}')
        save()
        return None


features = read(round_dir / 'screen_r1/out/flat_tops_catalogue_0.json')['features']
assert len(features) == 40 and all(f['attributes']['Year'] == 2019 for f in features)
locked = sorted(f['attributes']['OBJECTID'] for f in features)
naip = 'https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer'
bounds = meta['sources'][1]['study_bounds']['3857']
q = dict(f='json', bbox=','.join(map(str,bounds)), bboxSR=3857, imageSR=3857, size='2048,2048',
    format='png32', interpolation='RSP_BilinearInterpolation',
    mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster', lockRasterIds=locked, mosaicOperation='MT_FIRST')),
    renderingRule=json.dumps(dict(rasterFunction='NaturalColor')))
export = fetch('flat_tops_2019_export', naip + '/exportImage?' + urlencode(q), 30)
if export:
    e = export['extent']
    assert e['spatialReference'].get('latestWkid', e['spatialReference'].get('wkid')) == 3857
    assert max(abs(x-y) for x,y in zip(bounds,[e[k] for k in ('xmin','ymin','xmax','ymax')])) < 100
    href = export['href']
    assert urlparse(href).scheme == 'https' and urlparse(href).hostname == urlparse(naip).hostname
    raw = fetch('flat_tops_2019_image', href, 15, binary=True)
    if raw:
        target = a.out / 'flat_tops_naip_2019.png'
        raw.rename(target)
        report['responses'][-1]['path'] = target.relative_to(a.root).as_posix()
        report['flat_tops_image'] = dict(path=target.relative_to(a.root).as_posix(), sha256=sha(target),
            extent=e, width=export['width'], height=export['height'], object_ids=locked, year=2019,
            overview_only=True, not_claimed_latest=True)
endpoint = 'https://gis.gns.cri.nz/server/rest/services/NZL_GNS_250K_Geology_2023/NZL_GNS_250K_geology_FeatureService_NZ/FeatureServer/55'
fields = 'objectid,mapsymbol,mapname,descr,lithology,mainrock,rockgroup,confidence,obsmethod,posacc_m,source,resscale,captscale,featureid'
q = dict(f='json', where='1=1', geometry=','.join(map(str,meta['sources'][2]['study_bounds']['2193'])),
    geometryType='esriGeometryEnvelope', inSR=2193, spatialRel='esriSpatialRelIntersects', outSR=2193,
    outFields=fields, returnGeometry='true', geometryPrecision=1, maxAllowableOffset=10)
geology = fetch('canterbury_geology_generalized', endpoint + '/query?' + urlencode(q), 30)
if geology:
    assert not geology.get('exceededTransferLimit')
    report['canterbury_geology'] = dict(query_complete=True, features=len(geology['features']),
        geometry_generalization_m=10, coordinate_rounding_m=0.1, scale=250000,
        role_boundaries_qualified=False)
report.update(status='BOUNDED_FOLLOWUP_FINISHED_NOT_QUALIFIED', seconds=time.monotonic()-start)
save()
