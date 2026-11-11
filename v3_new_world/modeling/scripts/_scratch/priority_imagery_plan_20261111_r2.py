"""Next context plan using verified live WMS capabilities, no image rendering.
REUSE: priority_source_context_plan_20261111.py bbox binding and raw catalogue.
WMS 1.3 EPSG:4326 uses latitude/longitude bbox order; registry stores lon/lat.
"""
from pathlib import Path
from urllib.parse import urlencode,urlsplit,urlunsplit,parse_qsl
import json,xml.etree.ElementTree as ET
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'priority_qualification_imagery_plan_r2_20261111';O.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));P=B/'district_qualification_probe_r3_20261111/out';rows=read(B/'priority_source_plan_20261111/contexts.json')['rows'];assets=[]
for row in rows:
 uy=row['id'].startswith('uruguay');name='uruguay_official_ortho' if uy else 'modern_imagery_uppercase';cap=ET.fromstring((P/name/'response.bin').read_bytes());layer='ortofoto_nacional' if uy else 'esa-worldcover-s2rgbnir-10m-2021-v2_tcc'
 assert any(x.text==layer for x in cap.findall('.//{*}Layer/{*}Name'))
 endpoint=cap.find('.//{*}GetMap/{*}DCPType/{*}HTTP/{*}Get/{*}OnlineResource').get('{http://www.w3.org/1999/xlink}href')
 if endpoint=='http://titiler.terrascope.be/wms':endpoint='https://titiler.terrascope.be/wms'
 assert endpoint.startswith('https://')
 west,south,east,north=row['bbox_wgs84'];side=4096 if uy else 2600;version='1.1.1' if uy else '1.3.0'
 args=dict(SERVICE='WMS',VERSION=version,REQUEST='GetMap',LAYERS=layer,STYLES='',FORMAT='image/png',TRANSPARENT='TRUE',WIDTH=side,HEIGHT=side,BBOX=','.join(map(str,[west,south,east,north] if uy else [south,west,north,east])))
 args['SRS' if uy else 'CRS']='EPSG:4326'
 if not uy:args['TIME']='2021-01-01'
 assets.append(dict(id=row['id']+'_imagery',url=urlunsplit((*urlsplit(endpoint)[:3],urlencode(dict(parse_qsl(urlsplit(endpoint).query))|args),'')),bbox_wgs84=row['bbox_wgs84'],layer='Uruguay IDE national orthophotos 2017-2018' if uy else 'ESA WorldCover Sentinel-2 annual composite 2021, native 10 m',request_side=side,capabilities_path=str((P/name/'response.bin').relative_to(R)),role='Registered scientific imagery for source qualification; imagery, not elevation'))
cfg=dict(purpose='raw-gis-discovery',max_download_bytes=100000000,max_asset_bytes=40000000,assets=assets)
(O/'imagery.catalog.json').write_text(json.dumps(cfg,indent=2),encoding='utf-8');print([dict(id=a['id'],url=a['url']) for a in assets])
