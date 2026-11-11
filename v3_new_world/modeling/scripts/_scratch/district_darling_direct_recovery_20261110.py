"""Finish the locked lidar window through direct numeric export, retaining gaps.
Successful original payloads are reused by hash. Direct streaming avoids the
temporary-download URL that returned HTTP 502; it does not bypass access control.
"""
from pathlib import Path
from urllib.parse import urlencode
import json,hashlib,math,traceback,time
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_darling_direct_recovery_20261110/out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));ident='darling_downs_plain';row=next(r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows'] if r['id']==ident)
cfg=read(B/'district_queensland_samples_20261110/PLAN.json');binding=cfg['catalogue_bindings'][ident];raw=(ROOT/binding['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==binding['sha256'];cat=json.loads(raw)
fine=[f['attributes'] for f in cat['features'] if f['attributes'].get('category')==1 and f['attributes'].get('product_type')==8 and f['attributes'].get('res_type')==1 and 0<float(f['attributes'].get('res_value',999))<=1 and 'lidar' in str(f['attributes'].get('title','')).lower()];fine.sort(key=lambda f:(f['res_value'],f['objectid']));assert fine and len(fine)<=20
lat,lon=row['centre_latlon'];epsg=32700+int((lon+180)//6)+1;half=row['approved_half_km'];h=round(half*1300/25)*25;n=round(2*h/25);cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25;tr=from_origin(cx-h,cy+h,25,25);z=np.full((n,n),-9999,dtype='float32');support=np.zeros((n,n),dtype='uint8');tiles=[];deadline=time.monotonic()+200
mosaic=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=[f['objectid'] for f in fine],mosaicOperation='MT_FIRST'),separators=(',',':'))
for iy,y in enumerate(range(0,n,1024)):
    for ix,x in enumerate(range(0,n,1024)):
        key=f'{ident}_{iy}_{ix}';w=min(1024,n-x);hh=min(1024,n-y);left,top=tr*(x,y);right,bottom=tr*(x+w,y+hh);bounds=[left,bottom,right,top];record=dict(tile=key,requested_bounds=bounds)
        try:
            p=None
            for prior in ['district_queensland_recovery_20261110','district_queensland_samples_20261110']:
                folder=B/prior/'out'/(key+'_dem');mp=folder/'manifest.json'
                if not mp.exists():continue
                m=read(mp)
                if not m.get('download_complete'):continue
                candidate=folder/(key+'_dem_https')/'response.bin';assert hashlib.sha256(candidate.read_bytes()).hexdigest()==m['assets'][0]['sha256'];p=candidate;record['reused_manifest']=str(mp.relative_to(ROOT));break
            if p is None:
                if time.monotonic()+35>deadline:raise TimeoutError('Bounded direct recovery elapsed')
                q=dict(bbox=','.join(map(str,bounds)),bboxSR=epsg,imageSR=epsg,size=f'{w},{hh}',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',renderingRule=json.dumps(dict(rasterFunction='None')),adjustAspectRatio='false',f='image',mosaicRule=mosaic)
                url='https://spatial-img.information.qld.gov.au/arcgis/rest/services/Elevation/DEM_TimeSeries_AllUsers/ImageServer/exportImage?'+urlencode(q)
                with verified_windows_response(url,16*2**20,OUT/key):pass
                p=OUT/key/'response.bin';record['url']=url
            with rasterio.open(p) as ds:
                assert ds.count==1 and ds.shape==(hh,w) and ds.crs.to_epsg()==epsg and ds.res==(25,25) and np.allclose(ds.bounds,bounds,rtol=0,atol=.01)
                a=ds.read(1);valid=np.isfinite(a)&(a!=ds.nodata);assert not np.any(valid&((a<-15000)|(a>10000)));a=a.astype('float32');a[~valid]=-9999;z[y:y+hh,x:x+w]=a;support[y:y+hh,x:x+w][valid]=len(tiles)+1
                record.update(status='NUMERIC_READ',path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),valid_cells=int(valid.sum()),nodata=ds.nodata)
        except Exception as exc:record.update(status='FAILED',failure=str(exc));(WORK/(key+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
        tiles.append(record)
valid=support!=0;assert np.any(valid);p=OUT/(ident+'.tif')
with rasterio.open(p,'w',driver='GTiff',width=n,height=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(z,1)
with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),z)
np.savez_compressed(OUT/(ident+'_support.npz'),source_export_index=support)
result=dict(id=ident,bank=row['bank'],provider='Queensland government fine lidar DEMs, raster IDs locked',qualified=False,status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(ROOT)),grid_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),valid_cells=int(valid.sum()),total_cells=n*n,complete_request_set=all(t['status']=='NUMERIC_READ' for t in tiles),tiles=tiles,source_rasters=fine,catalogue_binding=binding,spacing_m=25,epsg=epsg,limitations=['Service bilinear numeric export; no coarse or bathymetric fallback.','Source lineage, datum, imagery, exclusions, coverage and no-copy qualification remain open.'])
(OUT/(ident+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');(OUT/'REPORT.json').write_text(json.dumps(dict(results=[result],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
