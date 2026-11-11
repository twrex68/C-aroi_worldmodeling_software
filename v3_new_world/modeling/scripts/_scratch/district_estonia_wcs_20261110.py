"""Retain numeric Estonian DTM10 WCS windows, with source georeferencing read back.
Reuses verified_windows_response and the established 25 m average warp.
Only approved source centres are queried; no terrain composition or admission.
"""
from pathlib import Path
import json,hashlib,sys,time,traceback,math,os
from urllib.parse import urlencode
import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.warp import reproject
from rasterio.enums import Resampling
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};deadline=time.monotonic()+cfg['worker_seconds'];results=[]
for ident in cfg['ids']:
    r=rows[ident];lat,lon=r['centre_latlon'];started=time.monotonic();result=dict(id=ident,bank=r['bank'],provider='Estonian Land and Spatial Development Board DTM 10 m WCS',qualified=False,tiles=[])
    try:
        epsg=3301
        half=r['approved_half_km'] or (40 if r['bank'].startswith('small-') else 20);h=round(half*1300/25)*25;n=round(2*h/25);assert n*n<=18_000_000
        if cfg.get('probe'):n=256;h=n*25/2
        cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25
        tr=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32');owners=np.zeros((n,n),dtype='uint16');complete=True
        for iy,y in enumerate(range(0,n,1024)):
            for ix,x in enumerate(range(0,n,1024)):
                if time.monotonic()+40>deadline:complete=False;break
                w=min(1024,n-x);hh=min(1024,n-y);left,top=tr*(x,y);right,bottom=tr*(x+w,y+hh)
                key=f'{ident}_{iy}_{ix}';folder=OUT/key
                args=[('service','WCS'),('version','2.0.1'),('request','GetCoverage'),('coverageId','dtm-10'),('format','image/tiff'),('subset',f'x({left},{right})'),('subset',f'y({bottom},{top})'),('scaleFactor','0.4'),('interpolation','AVERAGE')]
                url='https://teenus.maaamet.ee/ows/wcs-dtm?'+urlencode(args);tile=dict(id=key,url=url,requested_bounds=[left,bottom,right,top])
                try:
                    with verified_windows_response(url,32*2**20,folder) as f:f.read(1)
                    p=folder/'response.bin'
                    with rasterio.open(p) as ds:
                        assert ds.count==1 and ds.crs.to_epsg()==epsg and np.dtype(ds.dtypes[0]).kind in 'fi'
                        assert 20<=abs(ds.res[0])<=26 and 20<=abs(ds.res[1])<=26,(ds.res,ds.shape)
                        raw=ds.read(1);valid=np.isfinite(raw)&(raw!=ds.nodata);assert not np.any(valid&((raw<-1000)|(raw>9000)))
                        a=np.full((hh,w),-9999,dtype='float32');reproject(raw,a,src_transform=ds.transform,src_crs=ds.crs,src_nodata=ds.nodata,dst_transform=from_origin(left,top,25,25),dst_crs=ds.crs,dst_nodata=-9999,resampling=Resampling.average,num_threads=1)
                        good=a!=-9999;height[y:y+hh,x:x+w]=a;owners[y:y+hh,x:x+w][good]=len(result['tiles'])+1
                        tile.update(status='NUMERIC_READ',crs=ds.crs.to_wkt(),transform=list(ds.transform),shape=list(ds.shape),nodata=ds.nodata,valid_cells=int(good.sum()),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                except Exception as exc:tile.update(status='FAILED',failure=str(exc));complete=False
                result['tiles'].append(tile)
            if time.monotonic()+40>deadline:break
        good=height!=-9999;assert np.any(good),'No valid numeric elevation retained'
        p=OUT/(ident+'.tif')
        with rasterio.open(p,'w',driver='GTiff',height=n,width=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=tr,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
        with rasterio.open(p) as ds:assert np.array_equal(ds.read(1),height) and ds.res==(25,25)
        np.savez_compressed(OUT/(ident+'_support.npz'),source_index=owners)
        result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(ROOT)),grid_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),valid_cells=int(good.sum()),total_cells=n*n,complete_request_set=complete,probe_only=bool(cfg.get('probe')),approved_half_km=half,actual_half_km=h/1000,epsg=epsg,source_native_spacing_m=10,spacing_m=25,height_min=float(height[good].min()),height_max=float(height[good].max()),limitations=['Provider resampling and returned georeferencing are retained; native 10 m originals remain provider-hosted.','WCS metadata radiance unit label conflicts with the published elevation product.','Datum, complete land coverage, imagery, exclusions and variety remain unqualified.'])
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL_SOURCE_READ',failure=str(exc));(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    result['seconds']=time.monotonic()-started;(OUT/(ident+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
    if time.monotonic()+80>deadline:break
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[i for i in cfg['ids'] if i not in {r['id'] for r in results}],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
