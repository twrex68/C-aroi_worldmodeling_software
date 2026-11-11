"""Prepare one fresh index query and two original LiDAR files for a known edge.
REUSE CHECK: raw-GIS v8 owns all transfer; the retained selection supplies URLs.
No terrain, footprint adjustment, source substitution or admission runs here.
"""
from pathlib import Path
import json, urllib.parse
root = Path(__file__).resolve().parents[4]
cycle = root / 'ChatGPT/world_model/evidence/LP_R04_20261025'
selection = json.loads((cycle/'native_target_locations_20261110_r2/out/POLAND_SELECTION.json').read_text())
rows = [r for r in selection['candidates'] if r['fields']['format'] == 'ARC/INFO ASCII GRID']
assert len(rows) == 2 and all(r['fields']['char_przestrz']=='1.00 m' and r['fields']['uklad_h']=='PL-KRON86-NH' and r['fields']['zrodlo_danych']=='Skaning laserowy' for r in rows)
points = selection['selection']['points']
lon = [p['lonlat'][0] for p in points]; lat = [p['lonlat'][1] for p in points]
old = json.loads((cycle/'pl_sample_catalogue_20261110_r2/catalog.json').read_text())
url = next(r['url'] for r in old['assets'] if r['id']=='source_footprints')
parts = urllib.parse.urlsplit(url); query = dict(urllib.parse.parse_qsl(parts.query))
query['bbox'] = ','.join(map(str,[min(lat),min(lon),max(lat),max(lon)]))+',urn:ogc:def:crs:EPSG::4326'
query['typeNames'] = 'gugik:SkorowidzNMT2012'; query['count'] = '100'
metadata = urllib.parse.urlunsplit((parts.scheme,parts.netloc,parts.path,urllib.parse.urlencode(query),''))
for name,assets,total,per in [
    ('pl_native_index_20261110',[dict(id='source_footprints',url=metadata)],4*2**20,4*2**20),
    ('pl_native_files_20261110',[dict(id='native_'+r['feature_id']['{http://www.opengis.net/gml/3.2}id'].split('.')[-1],url=r['fields']['url_do_pobrania']) for r in rows],160*2**20,80*2**20)]:
    folder=cycle/name; folder.mkdir()
    with (folder/'catalog.json').open('x',encoding='utf-8') as f:
        json.dump(dict(purpose='raw-gis-discovery',max_download_bytes=total,max_asset_bytes=per,assets=assets),f,indent=2)
    with (folder/'PREFLIGHT.json').open('x',encoding='utf-8') as f:
        json.dump(dict(source_selection='native_target_locations_20261110_r2/out/POLAND_SELECTION.json',selected_sheets=rows,
            fixed_points=points,limits=dict(memory_bytes=32*2**30,cpu_count=4,min_free_bytes=64*2**30,
            output_bytes=192*2**20,worker_seconds=180,owner_seconds=210),eligible=False,mask_round_held=True),f,indent=2)
