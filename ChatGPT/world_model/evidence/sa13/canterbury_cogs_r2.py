"""Bounded direct LINZ imagery COG read using existing grid and GDAL methods.

Metadata I/O may overlap; raster reads and numerical work remain serial.
This is a registered imagery acquisition, not a review-plate rendering.
"""
import argparse,hashlib,json,math,os,time
from pathlib import Path
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
CA='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['GDAL_CURL_CA_BUNDLE']=CA;os.environ['PROJ_CURL_CA_BUNDLE']=CA
import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();(a.out/'metadata').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
start=time.monotonic();deadline=start+84
old=a.root/'ChatGPT/world_model/evidence/sq13'
c=read(old/'metadata_r1/out/canterbury_2024_collection.json')
b=read(old/'metadata_r1/out/REPORT.json')['sources'][2]['study_bounds']['2193']
grid=read(a.root/'ChatGPT/world_model/evidence/LP_R04_20261025/district_linz_plan_20261110/out/PLAN.json')['inferred_grid']
alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ'
row_number=lambda s:alphabet.index(s[0])*len(alphabet)+alphabet.index(s[1])
origin=row_number('AS');base='https://nz-imagery.s3.ap-southeast-2.amazonaws.com/canterbury/canterbury_2024_0.2m/rgb/2193/'
requests=[]
for link in c['links']:
    if link['rel']!='item':continue
    name=Path(link['href']).stem;sheet,scale,part=name.split('_')
    assert scale=='5000'
    rr=row_number(sheet[:2])-origin;cc=int(sheet[2:])-21
    r,cx=int(part[:2])-1,int(part[2:])-1
    west=grid['west']+cc*24000+cx*2400;north=grid['north']-rr*36000-r*3600
    box=[west,north-3600,west+2400,north]
    if box[0]<b[2] and box[2]>b[0] and box[1]<b[3] and box[3]>b[1]:
        requests.append(dict(id=name,url=urljoin(base,link['href']),expected_sha256=link['file:checksum'][4:],inferred_bbox=box))
report=dict(status='IN_PROGRESS',candidate_tiles=len(requests),metadata=[],tiles=[],qualified=False,
    native_resolution_m=.2,output_resolution_m=25,independent_layout=False,metadata_threads=4,numerical_threads=1)
def save():(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
save()
tx=Transformer.from_crs(4326,2193,always_xy=True)
def metadata(req):
    row=dict(req)
    if time.monotonic()+12>deadline:row['status']='NOT_ATTEMPTED_TIME_RESERVE';return row
    try:
        folder=a.out/'metadata'/req['id']
        with verified_windows_response(req['url'],100_000,folder,request_seconds=6):pass
        p=folder/'response.bin';assert sha(p)==req['expected_sha256']
        obj=read(p);coords=obj['geometry']['coordinates'][0]
        xy=[tx.transform(*v) for v in coords];actual=[min(v[0] for v in xy),min(v[1] for v in xy),max(v[0] for v in xy),max(v[1] for v in xy)]
        assert max(abs(x-y) for x,y in zip(actual,req['inferred_bbox']))<1
        asset=obj['assets']['visual']
        row.update(status='VERIFIED',url=urljoin(req['url'],asset['href']),metadata_path=p.relative_to(a.root).as_posix(),
            metadata_sha256=sha(p),native_file_sha256_expected=asset.get('file:checksum'),native_file_hash_verified=False,
            properties=obj['properties'])
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    return row
# Small batches keep every finished metadata result durable before more I/O.
with ThreadPoolExecutor(max_workers=4) as pool:
    for offset in range(0,len(requests),16):
        if time.monotonic()+15>deadline:break
        batch=list(pool.map(metadata,requests[offset:offset+16]));report['metadata'].extend(batch);save()
        if batch and all(r['status']=='FAILED' for r in batch):break
        # Reserve a useful portion of the stage for actual raster reads.
        if time.monotonic()-start>30:break
left=math.floor(b[0]/25)*25;top=math.ceil(b[3]/25)*25
w=math.ceil((b[2]-left)/25);h=math.ceil((top-b[1])/25)
rgb=np.zeros((3,h,w),np.uint8);owner=np.zeros((h,w),np.uint16)
with rasterio.Env(GDAL_CACHEMAX=64*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='5',
    GDAL_HTTP_CONNECTTIMEOUT='3',GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif,.tiff'):
    for index,m in enumerate(report['metadata'],1):
        if m['status']!='VERIFIED':continue
        if time.monotonic()+9>deadline:break
        row=dict(id=m['id'],url=m['url'],metadata_sha256=m['metadata_sha256'])
        try:
            url='/vsicurl/'+m['url']
            with rasterio.open(url) as native:
                assert native.crs.to_epsg()==2193 and native.count>=3 and native.dtypes[0]=='uint8'
                step=max(native.res);assert abs(step-.2)<1e-6
                ovs=native.overviews(1);choices=[(i,v) for i,v in enumerate(ovs) if step*v<=25]
                oi,factor=choices[-1] if choices else (None,1)
                nb=list(native.bounds);assert max(abs(x-y) for x,y in zip(nb,m['inferred_bbox']))<1
            kw={} if oi is None else dict(overview_level=oi)
            with rasterio.open(url,**kw) as ds:
                data=ds.read((1,2,3),out_shape=(3,144,96),resampling=Resampling.average)
                mask=ds.read_masks(1,out_shape=(144,96),resampling=Resampling.nearest)>0
            west,bottom,east,north=m['inferred_bbox'];r0=round((top-north)/25);c0=round((west-left)/25)
            r1=max(0,r0);c1=max(0,c0);r2=min(h,r0+144);c2=min(w,c0+96)
            sl=(slice(r1,r2),slice(c1,c2));ss=(slice(r1-r0,r2-r0),slice(c1-c0,c2-c0))
            take=mask[ss]&(owner[sl]==0)
            rgb[:,sl[0],sl[1]][:,take]=data[:,ss[0],ss[1]][:,take];owner[sl][take]=index
            row.update(status='READ',overview_factor=factor,effective_input_resolution_m=step*factor,contributed_pixels=int(take.sum()),mask_is_overview_diagnostic=True)
        except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
        report['tiles'].append(row);save()
transform=from_origin(left,top,25,25)
path=a.out/'canterbury_linz_2024.tif'
with rasterio.open(path,'w',driver='GTiff',width=w,height=h,count=4,dtype='uint8',crs='EPSG:2193',transform=transform,compress='deflate') as dst:
    dst.write(rgb,indexes=(1,2,3));dst.write((owner>0).astype(np.uint8)*255,4)
np.savez_compressed(a.out/'canterbury_image_owner.npz',owner=owner)
report.update(status='BOUNDED_COG_READ_FINISHED_NOT_QUALIFIED',seconds=time.monotonic()-start,
    image_path=path.relative_to(a.root).as_posix(),image_sha256=sha(path),shape=[h,w],transform=list(transform)[:6],
    covered_pixels=int((owner>0).sum()),complete_request_set=len(report['tiles'])==len(requests) and all(r['status']=='READ' for r in report['tiles']),
    unattempted_metadata=len(requests)-len(report['metadata']),image_mask_not_exact_native_eligibility=True)
save()
