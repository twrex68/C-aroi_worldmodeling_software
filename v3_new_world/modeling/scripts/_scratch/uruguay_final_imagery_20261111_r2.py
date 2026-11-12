"""Acquire source-only aerial tiles covering every surviving candidate cell.

Reuse the proven IDE orthophoto endpoint and bounded verified transport.
These are raw provider images, not generated comparison layouts.
"""
from pathlib import Path
from urllib.parse import urlencode
import argparse
import hashlib
import json
import math
import sys
import time

from PIL import Image
from rasterio.warp import transform_bounds
from c1_etopo_windows_v11 import verified_windows_response

R = Path(__file__).resolve().parents[4]
B = R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
ap = argparse.ArgumentParser()
ap.add_argument('--out', type=Path, required=True)
ap.add_argument('--resume-manifest', type=Path)
a = ap.parse_args()
a.out.mkdir()
sys.stdout = (a.out/'stdout.txt').open('x', buffering=1)
sys.stderr = (a.out/'stderr.txt').open('x', buffering=1)
plan = read(B/'uruguay_final_cut_plan_20261111/out/REPORT.json')
prior = read(a.resume_manifest)['assets'] if a.resume_manifest else []
prior_failures = [r for r in prior if r.get('failure')]
prior = [r for r in prior if not r.get('failure')]
done = {r['id'] for r in prior}
assets = list(prior)
todo = [t for t in plan['imagery_tiles'] if t['screened_candidate_km2'] > 0 and t['id'] not in done]
deadline = time.monotonic()+240
for tile in todo:
    if time.monotonic()+35 > deadline:
        break
    name = tile['id']
    wgs = transform_bounds(plan['crs'], 'EPSG:4326', *tile['bounds_utm'], densify_pts=21)
    url = 'https://mapas.ide.uy/geoserver-raster/ortofotos/ows?'+urlencode(dict(
        SERVICE='WMS', VERSION='1.1.1', REQUEST='GetMap', LAYERS='ortofoto_nacional', STYLES='',
        FORMAT='image/png', TRANSPARENT='TRUE', WIDTH=1600, HEIGHT=1600,
        BBOX=','.join(map(str, wgs)), SRS='EPSG:4326'))
    row = dict(tile, url=url, bbox_wgs84=wgs, requested_size=[1600, 1600],
               nominal_requested_sampling_m=5, imagery_epoch='2017-2018 national orthophotos')
    try:
        dest = a.out/name
        with verified_windows_response(url, 12_000_000, dest, request_seconds=30):
            pass
        p = dest/'response.bin'
        with Image.open(p) as im:
            assert im.size == (1600, 1600) and im.format == 'PNG'
            im.verify()
        raw = p.read_bytes()
        row.update(path=str(p.relative_to(R)), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    except Exception as exc:
        row['failure'] = repr(exc)
    assets.append(row)
    (a.out/(name+'.json')).write_text(json.dumps(row, indent=2), encoding='utf-8')
    print(json.dumps(dict(id=name, bytes=row.get('bytes'), failure=row.get('failure'))), flush=True)
manifest = dict(prior_failures=prior_failures, prior_manifest=str(a.resume_manifest), prior_manifest_sha256=hashlib.sha256(a.resume_manifest.read_bytes()).hexdigest(), assets=assets, unattempted=[t['id'] for t in todo if t['id'] not in {r['id'] for r in assets}],
                raw_provider_images=True, comparison_layouts=0, terrain_attempts=0,
                source_plan_sha256=hashlib.sha256((B/'uruguay_final_cut_plan_20261111/out/REPORT.json').read_bytes()).hexdigest(),
                attribution='IDE Uruguay national orthophotos 2017-2018, official open geoservice. Source screening only.')
(a.out/'MANIFEST.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
print(json.dumps(dict(completed=sum('path' in x for x in assets), failures=sum('failure' in x for x in assets),
                      unattempted=manifest['unattempted'])), flush=True)
