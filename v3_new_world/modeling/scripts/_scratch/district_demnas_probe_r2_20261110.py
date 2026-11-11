"""Read the uniform DEMNAS product directly; component lineage stays unresolved.
The service advertises only the 0.27 arcsec F32 DEMNAS product and None function.
Its catalogue requests timed out. This retains numeric samples, never admission.
"""
from pathlib import Path
from urllib.parse import urlencode
import json,hashlib,sys,math,time,traceback
import numpy as np
import rasterio
from pyproj import Transformer
from c1_etopo_windows_v10 import verified_windows_response
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
mp=B/'district_secondary_metadata_20261110/out/demnas_service/demnas_service_https/response.bin';m=read(mp);assert m['name']=='DEMNAS/DEM_Indonesia' and m['pixelType']=='F32' and m['bandCount']==1 and m['pixelSizeX']*111320<10
rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};results=[];deadline=time.monotonic()+cfg['worker_seconds']
for ident in cfg['ids']:
    row=rows[ident];result=dict(id=ident,bank=row['bank'],provider=row['provider'],qualified=False)
    try:
        assert row['provider']=='DEMNAS';lat,lon=row['centre_latlon'];epsg=(32600 if lat>=0 else 32700)+int((lon+180)//6)+1;half=row['approved_half_km'] or 20;h=round(half*1300/25)*25;n=round(2*h/25)
        n=256;h=n*25/2;result['probe_only']=True
        cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25;bounds=[cx-h,cy-h,cx+h,cy+h]
        query=dict(bbox=','.join(map(str,bounds)),bboxSR=epsg,imageSR=epsg,size=f'{n},{n}',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',renderingRule=json.dumps(dict(rasterFunction='None')),adjustAspectRatio='false',f='image')
        url='https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer/exportImage?'+urlencode(query)
        with verified_windows_response(url,96*2**20,OUT/ident):pass
        p=OUT/ident/'response.bin'
        with rasterio.open(p) as ds:
            assert ds.count==1 and ds.shape==(n,n) and ds.crs.to_epsg()==epsg and np.allclose(ds.res,(25,25)) and np.allclose(ds.bounds,bounds,atol=.01,rtol=0)
            a=ds.read(1,masked=True);v=a.compressed();v=v[np.isfinite(v)];assert len(v) and v.min()>-15000 and v.max()<10000 and v.std()>.08
            result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(p.relative_to(ROOT)),grid_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),valid_cells=len(v),total_cells=n*n,shape=[n,n],epsg=epsg,spacing_m=25,approved_half_km=half,context_half_km=h/1000,height_min=float(v.min()),height_max=float(v.max()),height_std=float(v.std()),source_service_metadata_sha256=hashlib.sha256(mp.read_bytes()).hexdigest(),component_lineage_verified=False,limitations=['Uniform fine product binding, without component raster catalogue: catalogue queries timed out.', 'DEMNAS mixed sensor surface/terrain treatment, datum, vegetation and licence qualification remain open.', 'No source mask or admission; interpolation is service bilinear at retained 25 m.'])
    except Exception as exc:result.update(status='ACQUISITION_OR_READBACK_FAILED',failure=str(exc));(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    (OUT/(ident+'.READBACK.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');results.append(result)
    if time.monotonic()+45>deadline:break
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,unattempted=[i for i in cfg['ids'] if i not in {r['id'] for r in results}],layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
