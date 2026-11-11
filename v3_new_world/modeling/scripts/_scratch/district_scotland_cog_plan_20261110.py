"""Bind exact Scottish product URLs, with bounded groups for the large islands."""
from pathlib import Path
import json,hashlib
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
OUT=B/'district_scotland_cog_plan_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
report=read(B/'district_scotland_metadata_20261110/out/REPORT.json');groups={0:{},1:{},2:{}};gaps=[]
for row in report['results']:
    assert row['complete'];products=[]
    for page in row['pages']:
        p=ROOT/page['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==page['sha256'];products+=json.loads(raw)['result']
    if not products:gaps.append(row['id']);continue
    unique={p['data']['product']['http']['url']:p for p in products};products=list(unique.values())
    # Main national or phase mosaics first, small site projects last. Overlap
    # semantics remain explicitly first-valid, pending seam/age qualification.
    products.sort(key=lambda p:('/hes/' in p['collectionName'],p['collectionName'],p['name']))
    assets=[dict(url=p['data']['product']['http']['url'],product_id=p['id'],product_name=p['name'],collection=p['collectionName'],source_metadata=p['metadata'],footprint=p['footprint']) for p in products]
    assert len(assets)<=2400,'Additional bounded grouping required'
    for i in range(0,len(assets),800):groups[i//800][row['id']]=assets[i:i+800]
for part,assets in groups.items():
    if not assets:continue
    plan=dict(campaign=f'ChatGPT/world_model/evidence/LP_R04_20261025/district_scotland_cog_p{part}_20261110',worker_seconds=1800,ids=list(assets),assets=assets,actual_providers={i:'Scottish government open lidar DTM, source collection lineage retained' for i in assets},part=part,empty_catalogues=gaps,rule='Parts retain the same requested window; union is not additional source count.')
    (OUT/f'PLAN_{part}.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
