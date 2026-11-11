"""Read official OPW DTM members into the approved Connemara window.
REUSE: verified Windows HTTPS, explicit native provenance, 25 m average warp.
The preserved DSM members are not selected and missing coverage stays nodata.
"""
from pathlib import Path
import json,hashlib,zipfile,time,traceback
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import from_origin
from rasterio.warp import reproject
from rasterio.enums import Resampling
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_ireland_samples_20261110/out';O.mkdir();W=O.with_name('work');W.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
cat=B/'district_ireland_final_tiles_20261110/out/connemara_nasc/connemara_nasc_https/response.bin'
rows=read(cat)['features'];row=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']=='connemara')
lat,lon=row['centre_latlon'];epsg=32629;cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat)
cx=round(cx/25)*25;cy=round(cy/25)*25;h=round(row['approved_half_km']*1300/25)*25;n=round(2*h/25)
tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32');owners=np.zeros((n,n),dtype='uint16')
result=dict(id='connemara',bank='E2',provider='GSI and OPW NASC, 2011 lidar DTM',catalogue=str(cat.relative_to(R)),catalogue_sha256=sha(cat),qualified=False,tiles=[])
deadline=time.monotonic()+450
for feature in rows:
    if time.monotonic()+40>deadline:break
    a=feature['attributes'];tile=dict(attributes=a)
    try:
        url=a['DATA_URL'];assert url.startswith('https://gsi.geodata.gov.ie/downloads/LiDAR/OPW_NASC/')
        if a['DATA_NAME']=='OPW_42':p=B/'district_ireland_archive_probe_20261110/out/native_https/response.bin'
        else:
            folder=O/(a['DATA_NAME']+'_https')
            with verified_windows_response(url,64*2**20,folder) as response:response.read(1)
            p=folder/'response.bin'
        tile.update(archive=str(p.relative_to(R)),archive_sha256=sha(p))
        with zipfile.ZipFile(p) as z:
            names=[i for i in z.infolist() if i.filename.upper().endswith('_DTM.TIF')]
            assert len(names)==1 and names[0].file_size<=64*2**20
            raw=z.read(names[0]);tile.update(member=names[0].filename,member_sha256=hashlib.sha256(raw).hexdigest(),licence=z.read('Copyright_and_Licence.txt').decode('utf-8',errors='replace'))
        with MemoryFile(raw) as mem,mem.open() as ds:
            assert ds.count==1 and ds.crs and ds.res==(2,2) and ds.nodata is not None
            arr=ds.read(1);good=(arr!=ds.nodata)&np.isfinite(arr);assert not np.any(good&((arr < -1000)|(arr>5000)))
            a25=np.full_like(height,-9999);reproject(arr,a25,src_transform=ds.transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=tr,dst_crs=f'EPSG:{epsg}',dst_nodata=-9999,resampling=Resampling.average,num_threads=1)
            take=(a25!=-9999)&(height==-9999);height[take]=a25[take];owners[take]=len(result['tiles'])+1
            tile.update(status='NUMERIC_READ',crs=ds.crs.to_wkt(),transform=list(ds.transform),nodata=ds.nodata,native_shape=list(ds.shape),contributed_cells=int(take.sum()))
    except Exception as e:tile.update(status='FAILED',failure=repr(e));(W/(a['DATA_NAME']+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    result['tiles'].append(tile)
good=height!=-9999
if good.any():
    p=O/'connemara.tif'
    with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
    with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),height) and ds.res==(25,25) and ds.transform==tr
    np.savez_compressed(O/'connemara_support.npz',source_index=owners)
    result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(R)),grid_sha256=sha(p),valid_cells=int(good.sum()),total_cells=n*n,source_native_spacing_m=2,spacing_m=25,approved_half_km=row['approved_half_km'],context_half_km=h/1000,height_min=float(height[good].min()),height_max=float(height[good].max()))
else:result.update(status='FAILED_OR_NO_VALID_COVERAGE',valid_cells=0,total_cells=n*n)
result['complete_request_set']=len(result['tiles'])==len(rows) and all(t['status']=='NUMERIC_READ' for t in result['tiles'])
result['limitations']=['Partial native survey footprint; not a complete source bank example.','Native vertical datum, imagery, exclusions, land cover and variety remain to be qualified.','First-valid native source priority; no height fitting or coarse fallback.']
(O/'connemara.READBACK.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(O/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
