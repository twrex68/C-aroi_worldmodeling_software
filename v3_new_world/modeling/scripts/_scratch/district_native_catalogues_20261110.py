"""Reuse the installed, certificate-verifying Windows HTTPS diagnostic.
Only public metadata is fetched; no certificate bypass or account workflow.
"""
from pathlib import Path
import json, math, subprocess, sys, time
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_native_catalogues_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
deadline=time.monotonic()+1100
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def fetch(name,url):
    if time.monotonic()+45>deadline:raise TimeoutError('Bounded catalogue allocation exhausted')
    campaign=OUT/name;campaign.mkdir();config=OUT/(name+'.config.json')
    save(config,dict(campaign=str(campaign.relative_to(ROOT)),url=url))
    with (WORK/(name+'.log')).open('x') as log:
        p=subprocess.run([sys.executable,'-B',str(ROOT/'v3_new_world/modeling/scripts/_scratch/probe_native_https_20261110.py'),str(config)],stdout=log,stderr=log)
    result=read(campaign/'out/RESULT.json');stats=read(campaign/'out/curl_stats.json')
    evidence=dict(id=name,returncode=p.returncode,http_status=stats['http_code'],certificate_verification=True,sha256=result.get('sha256'))
    if p.returncode or stats['http_code']!=200:return None,evidence
    try:body=read(campaign/'out/response.txt')
    except ValueError:return None,evidence
    return body,evidence
results=[]
initial={
 'pgc_collections':'https://stac.pgc.umn.edu/api/v1/collections',
 'linz_catalog':'https://nz-elevation.s3-ap-southeast-2.amazonaws.com/catalog.json',
 'canada_collections':'https://datacube.services.geo.ca/stac/api/collections',
 'kartverket_service':'https://hoydedata.no/arcgis/rest/services/DTM/ImageServer?f=json',
 'arctic_service':'https://overlord.pgc.umn.edu/arcgis/rest/services/elevation/pgc_arcticdem_mosaics_latest/ImageServer?f=json',
 'swiss_collection':'https://data.geo.admin.ch/api/stac/v1/collections/ch.swisstopo.swissalti3d',
}
available={}
for name,url in initial.items():
    body,evidence=fetch(name,url);results.append(evidence);available[name]=body
rows=read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']
if available['pgc_collections']:
    ids={c['id'] for c in available['pgc_collections']['collections']}
    for row in rows:
        if not row['provider'].startswith(('ARCTICDEM','EARTHDEM','HMA8')):continue
        collection='arcticdem-mosaics-v4.1-2m' if row['provider'].startswith('ARCTICDEM') else 'earthdem-strips-s2s041-2m'
        assert collection in ids
        lat,lon=row['centre_latlon'];half=1.3*(row['approved_half_km'] or 20)
        bbox=[lon-half/(111.32*math.cos(math.radians(lat))),lat-half/111.1,lon+half/(111.32*math.cos(math.radians(lat))),lat+half/111.1]
        url='https://stac.pgc.umn.edu/api/v1/search?'+urlencode(dict(collections=collection,bbox=','.join(map(str,bbox)),limit=100))
        body,evidence=fetch(row['id'],url)
        evidence.update(bank=row['bank'],collection=collection,search_bbox_wgs84=bbox)
        if body is not None:evidence.update(returned_features=len(body.get('features',[])),has_next=any(l.get('rel')=='next' for l in body.get('links',[])),error=body.get('error'))
        results.append(evidence);save(OUT/(row['id']+'.receipt.json'),evidence)
save(OUT/'REPORT.json',dict(status='PUBLIC_METADATA_ONLY',results=results,layouts=0,terrain_attempts=0))
