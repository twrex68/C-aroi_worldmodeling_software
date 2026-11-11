"""Verify LINZ metadata checksums and bind actual intersecting numeric assets."""
from pathlib import Path
from urllib.parse import urljoin
import json,hashlib
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
OUT=B/'district_linz_cog_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
old=read(B/'district_linz_plan_20261110/out/PLAN.json');assets={s:[] for s in old['targets']};missing=[];checks=[]
tx=Transformer.from_crs(4326,2193,always_xy=True)
for req in old['requests']:
    p=B/'district_linz_metadata_20261110/out'/req['id']/(req['id']+'_https/response.bin')
    if not p.exists():missing.append(req['id']);continue
    raw=p.read_bytes();digest=hashlib.sha256(raw).hexdigest();assert digest==req['expected_sha256'],req['id']
    item=json.loads(raw);assert item['id']==req['id'];xy=[tx.transform(*v) for v in item['geometry']['coordinates'][0]]
    bbox=[min(v[0] for v in xy),min(v[1] for v in xy),max(v[0] for v in xy),max(v[1] for v in xy)]
    assert max(abs(a-b) for a,b in zip(bbox,req['inferred_bbox_nztm']))<1,('Grid discovery inference mismatch',req['id'],bbox,req['inferred_bbox_nztm'])
    asset=item['assets']['visual'];assert 'geotiff' in asset['type']
    hit=[]
    for ident,t in old['targets'].items():
        if bbox[0]<t[2] and bbox[2]>t[0] and bbox[1]<t[3] and bbox[3]>t[1]:
            hit.append(ident);assets[ident].append(dict(url=urljoin(req['url'],asset['href']),stac_id=item['id'],stac_sha256=digest,whole_native_file_sha256=asset['file:checksum'][4:],whole_native_file_hash_verified=False,stac_properties=item['properties'],source_stac_links=[l for l in item['links'] if l['rel']=='derived_from']))
    checks.append(dict(id=item['id'],metadata_sha256=digest,intersecting_sources=hit,actual_bbox_nztm=bbox))
plan=dict(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_cog_20261110',worker_seconds=1700,ids=[k for k,v in assets.items() if v],assets=assets,actual_providers={k:'LINZ national 1 m DTM, survey lineage retained in STAC' for k in assets},missing_metadata=missing,checks=checks)
(OUT/'PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
