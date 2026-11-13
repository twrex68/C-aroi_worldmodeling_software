"""Resolve frozen DEM contributor item metadata; never infer pixel priority."""
import argparse,hashlib,json,time
from pathlib import Path
from urllib.parse import urlparse
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();(a.out/'items').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
p=a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_cog_20261110/out/canterbury_foothills.READBACK.json'
old=read(p);requests={}
for parent in old['source_files']:
    for link in parent['source_stac_links']:
        if link['rel']!='derived_from':continue
        uri=urlparse(link['href']);assert uri.scheme=='s3' and uri.netloc=='nz-elevation'
        url='https://nz-elevation.s3.ap-southeast-2.amazonaws.com'+uri.path
        row=requests.setdefault(url,dict(url=url,expected_sha256=link['file:checksum'][4:],parents=[]))
        assert row['expected_sha256']==link['file:checksum'][4:];row['parents'].append(parent['stac_id'])
assert len(requests)==584
start=time.monotonic();deadline=start+22
report=dict(status='IN_PROGRESS',source_path=p.relative_to(a.root).as_posix(),source_sha256=sha(p),candidate_items=584,items=[],
    exact_pixel_priority_resolved=False,qualified=False,source_heights_unchanged=True)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
def fetch(pair):
    index,req=pair;row=dict(req)
    if time.monotonic()+6>deadline:return dict(row,status='NOT_ATTEMPTED_TIME_RESERVE')
    try:
        folder=a.out/'items'/str(index)
        with verified_windows_response(req['url'],300000,folder,request_seconds=5):pass
        p=folder/'response.bin';digest=sha(p);obj=read(p)
        row.update(path=p.relative_to(a.root).as_posix(),sha256=digest,bytes=p.stat().st_size,
            status='VERIFIED' if digest==req['expected_sha256'] else 'IDENTITY_MISMATCH',
            id=obj['id'],geometry=obj['geometry'],properties=obj['properties'],assets=obj.get('assets'),
            survey=urlparse(req['url']).path.split('/')[2])
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    return row
cached=read(a.root/'ChatGPT/world_model/evidence/cq13/survey_r1/out/REPORT.json')
cached_by_url={r['url']:r for r in cached['items'] if r['status']=='VERIFIED'}
for r in cached_by_url.values():assert sha(a.root/r['path'])==r['expected_sha256']
report['items']=list(cached_by_url.values());report['reused_verified_items']=len(cached_by_url)
save();rows=[(i,r) for i,r in enumerate(requests.values()) if r['url'] not in cached_by_url]
with ThreadPoolExecutor(max_workers=4) as pool:
    for i in range(0,len(rows),16):
        batch=list(pool.map(fetch,rows[i:i+16]));report['items'].extend(batch);save()
        if all(x['status'] in ('FAILED','NOT_ATTEMPTED_TIME_RESERVE') for x in batch):break
        if time.monotonic()+6>deadline:break
report.update(status='ITEM_METADATA_CHECK_COMPLETE_NOT_PIXEL_ATTRIBUTION',seconds=time.monotonic()-start,
    verified=sum(r['status']=='VERIFIED' for r in report['items']),identity_mismatches=sum(r['status']=='IDENTITY_MISMATCH' for r in report['items']),
    failed=sum(r['status']=='FAILED' for r in report['items']),unattempted=584-len(report['items']))
save()
