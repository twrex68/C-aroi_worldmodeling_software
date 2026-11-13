"""Resume sa13's LINZ COG reader with bounded independent tile handles.

Four reader threads share no dataset object. Composition and publication remain
serial. Native elevation, existing imagery and closed evidence are read-only.
"""
import argparse,hashlib,json,math,os,time
from pathlib import Path
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
CA='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['GDAL_CURL_CA_BUNDLE']=CA;os.environ['PROJ_CURL_CA_BUNDLE']=CA
os.environ['GDAL_NUM_THREADS']='1'
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.shutil import copy as raster_copy
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();(a.out/'metadata').mkdir();(a.out/'tiles').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
start=time.monotonic();deadline=start+185
old=a.root/'ChatGPT/world_model/evidence/sa13'
prior=read(old/'canterbury_cogs_r2/out/REPORT.json')
c=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/canterbury_2024_collection.json')
b=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/REPORT.json')['sources'][2]['study_bounds']['2193']
grid=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_plan_20261110/out/PLAN.json')['inferred_grid']
alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ';row_number=lambda s:alphabet.index(s[0])*len(alphabet)+alphabet.index(s[1])
origin=row_number('AS');base='https://nz-imagery.s3.ap-southeast-2.amazonaws.com/canterbury/canterbury_2024_0.2m/rgb/2193/'
requests=[]
for link in c['links']:
    if link['rel']!='item':continue
    name=Path(link['href']).stem;sheet,scale,part=name.split('_');assert scale=='5000'
    rr=row_number(sheet[:2])-origin;cc=int(sheet[2:])-21;r,cx=int(part[:2])-1,int(part[2:])-1
    west=grid['west']+cc*24000+cx*2400;north=grid['north']-rr*36000-r*3600
    box=[west,north-3600,west+2400,north]
    if box[0]<b[2] and box[2]>b[0] and box[1]<b[3] and box[3]>b[1]:
        requests.append(dict(id=name,url=urljoin(base,link['href']),expected_sha256=link['file:checksum'][4:],inferred_bbox=box))
assert len(requests)==prior['candidate_tiles']==345
old_meta={r['id']:r for r in prior['metadata']};old_tiles={r['id']:r for r in prior['tiles'] if r['status']=='READ'}
assert len(old_meta)==112 and len(old_tiles)==46
report=dict(status='IN_PROGRESS',candidate_tiles=345,metadata=[],tiles=[],qualified=False,
    source_reader='ChatGPT/world_model/evidence/sa13/canterbury_cogs_r2.py',
    source_reader_sha256=sha(old/'canterbury_cogs_r2.py'),
    prior_report_sha256=sha(old/'canterbury_cogs_r2/out/REPORT.json'),prior_image_sha256=prior['image_sha256'],
    native_resolution_m=.2,output_resolution_m=25,reader_threads=4,per_reader_gdal_threads=1,
    native_whole_file_checksums_verified=False,image_mask_not_exact_native_eligibility=True,
    source_use_manifest_unchanged=True,qualified_examples=0,new_layouts=0,terrain_attempts=0)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
save()
tx=Transformer.from_crs(4326,2193,always_xy=True)
def metadata(req):
    row=dict(req)
    if req['id'] in old_meta:
        row=dict(old_meta[req['id']]);assert row['status']=='VERIFIED'
        assert sha(a.root/row['metadata_path'])==row['metadata_sha256']==req['expected_sha256']
        row['reused']=True;return row
    if time.monotonic()+12>deadline:
        row.update(status='NOT_ATTEMPTED_TIME_RESERVE');return row
    try:
        folder=a.out/'metadata'/req['id']
        with verified_windows_response(req['url'],100_000,folder,request_seconds=5):pass
        p=folder/'response.bin';assert sha(p)==req['expected_sha256'];obj=read(p)
        xy=[tx.transform(*v) for v in obj['geometry']['coordinates'][0]]
        actual=[min(v[0] for v in xy),min(v[1] for v in xy),max(v[0] for v in xy),max(v[1] for v in xy)]
        assert max(abs(x-y) for x,y in zip(actual,req['inferred_bbox']))<1
        asset=obj['assets']['visual']
        row.update(status='VERIFIED',url=urljoin(req['url'],asset['href']),metadata_path=p.relative_to(a.root).as_posix(),
            metadata_sha256=sha(p),native_file_sha256_expected=asset.get('file:checksum'),native_file_hash_verified=False,
            properties=obj['properties'],reused=False)
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    return row
with ThreadPoolExecutor(max_workers=4) as pool:
    for offset in range(0,len(requests),16):
        batch=list(pool.map(metadata,requests[offset:offset+16]));report['metadata'].extend(batch);save()
        if batch and all(r['status'] in ('FAILED','NOT_ATTEMPTED_TIME_RESERVE') for r in batch):break
        if time.monotonic()-start>85:break
old_image=a.root/prior['image_path'];assert sha(old_image)==prior['image_sha256']
with rasterio.open(old_image) as ds:
    rgba=ds.read();profile=ds.profile;transform=ds.transform
h,w=rgba.shape[1:];rgb=rgba[:3].copy();left,top=transform.c,transform.f
with np.load(old/'canterbury_cogs_r2/out/canterbury_image_owner.npz') as data:old_owner=data['owner']
owner=np.zeros_like(old_owner)
all_indices={req['id']:i for i,req in enumerate(requests,1)}
for i,m in enumerate(prior['metadata'],1):
    owner[old_owner==i]=all_indices[m['id']]
assert np.array_equal(rgba[3],(owner>0).astype('uint8')*255)
env=dict(GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='5',
    GDAL_HTTP_CONNECTTIMEOUT='3',GDAL_HTTP_MAX_RETRY='0',GDAL_NUM_THREADS='1',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif,.tiff')
def tile(m):
    row=dict(id=m['id'],url=m['url'],metadata_sha256=m['metadata_sha256'])
    if m['id'] in old_tiles:
        return dict(old_tiles[m['id']],reused=True),None,None
    if time.monotonic()+12>deadline:
        return dict(row,status='NOT_ATTEMPTED_TIME_RESERVE'),None,None
    try:
        with rasterio.Env(**env):
            url='/vsicurl/'+m['url']
            with rasterio.open(url,sharing=False) as native:
                assert native.crs.to_epsg()==2193 and native.count>=3 and native.dtypes[0]=='uint8'
                step=max(native.res);assert abs(step-.2)<1e-6
                choices=[(i,v) for i,v in enumerate(native.overviews(1)) if step*v<=25]
                oi,factor=choices[-1] if choices else (None,1)
                assert max(abs(x-y) for x,y in zip(list(native.bounds),m['inferred_bbox']))<1
            with rasterio.open(url,sharing=False,**({} if oi is None else dict(overview_level=oi))) as ds:
                data=ds.read((1,2,3),out_shape=(3,144,96),resampling=Resampling.average)
                mask=ds.read_masks(1,out_shape=(144,96),resampling=Resampling.nearest)>0
        row.update(status='READ',overview_factor=factor,effective_input_resolution_m=step*factor,reused=False)
        return row,data,mask
    except Exception as exc:return dict(row,status='FAILED',failure=f'{type(exc).__name__}: {exc}'),None,None
eligible=[m for m in report['metadata'] if m['status']=='VERIFIED']
with rasterio.Env(**env),ThreadPoolExecutor(max_workers=4) as pool:
    for offset in range(0,len(eligible),8):
        batch=eligible[offset:offset+8]
        for m,(row,data,mask) in zip(batch,pool.map(tile,batch)):
            if data is not None:
                p=a.out/'tiles'/(m['id']+'.npz');np.savez_compressed(p,rgb=data,valid=mask)
                row.update(tile_path=p.relative_to(a.root).as_posix(),tile_sha256=sha(p))
                west,bottom,east,north=m['inferred_bbox'];r0=(top-north)/25;c0=(west-left)/25
                assert r0==round(r0) and c0==round(c0);r0,c0=int(r0),int(c0)
                r1=max(0,r0);c1=max(0,c0);r2=min(h,r0+144);c2=min(w,c0+96)
                sl=(slice(r1,r2),slice(c1,c2));ss=(slice(r1-r0,r2-r0),slice(c1-c0,c2-c0))
                take=mask[ss]&(owner[sl]==0)
                rgb[:,sl[0],sl[1]][:,take]=data[:,ss[0],ss[1]][:,take];owner[sl][take]=all_indices[m['id']]
                row.update(contributed_pixels=int(take.sum()),mask_is_overview_diagnostic=True)
            report['tiles'].append(row)
        save()
        if time.monotonic()+12>deadline:break
path=a.out/'canterbury_linz_2024.tif'
with rasterio.open(path,'w',**profile) as dst:
    dst.write(rgb,indexes=(1,2,3));dst.write((owner>0).astype(np.uint8)*255,4)
np.savez_compressed(a.out/'canterbury_image_owner.npz',owner=owner)
png=a.out/'canterbury_linz_2024_raw.png';raster_copy(path,png,driver='PNG')
with rasterio.open(png) as ds:assert np.array_equal(ds.read(),np.concatenate([rgb,(owner>0)[None].astype('uint8')*255]))
read_ids={r['id'] for r in report['tiles'] if r['status']=='READ'}
report.update(status='RESUMED_COG_READ_FINISHED_NOT_QUALIFIED',seconds=time.monotonic()-start,
    image_path=path.relative_to(a.root).as_posix(),image_sha256=sha(path),shape=[h,w],transform=list(transform)[:6],
    raw_png_path=png.relative_to(a.root).as_posix(),raw_png_sha256=sha(png),
    covered_pixels=int((owner>0).sum()),previous_covered_pixels=prior['covered_pixels'],
    added_pixels=int((owner>0).sum())-prior['covered_pixels'],
    complete_request_set=len(read_ids)==len(requests),unread_candidate_tiles=len(requests)-len(read_ids),
    unattempted_metadata=len(requests)-len(report['metadata']))
save()
