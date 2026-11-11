"""Collect bounded 25 m source windows directly from official numeric COGs.
REUSE CHECK: the retained catalogue URLs, c1_dem_anchors_v9's GDAL average
warp and nodata-first mosaic convention, and the successful native COG witness.
This is source acquisition only. r7 admits unscaled UInt16 elevation demonstrated by the Haiti native witness.
r8 adds the documented UKCEH millimetre-to-metre unit conversion only.
Original hosted-file identities and effective
overview support are recorded; bank qualification and seam review remain open.
"""
from pathlib import Path
import hashlib,json,math,os,sys,time,traceback
CA='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['GDAL_CURL_CA_BUNDLE']=CA;os.environ['PROJ_CURL_CA_BUNDLE']=CA
import numpy as np
import rasterio
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,j):
    with p.open('x',encoding='utf-8') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
cfg=read(Path(sys.argv[1]));OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
deadline=time.monotonic()+cfg['worker_seconds'];rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']};rows.update(cfg.get('additional_approved_rows',{}))
results=[]
for ident in cfg['ids']:
    started=time.monotonic();row=rows[ident];lat,lon=row['centre_latlon'];provider=row['provider'].split()[0]
    result=dict(id=ident,bank=row['bank'],provider=row['provider'],qualified=False,source_files=[])
    try:
        half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20);h=round(half*1.3*1000/25)*25;n=round(2*h/25)
        assert n*n<=18_000_000,'Bounded source-only output allocation exceeded'
        epsg=(32600 if lat>=0 else 32700)+min(60,max(1,int((lon+180)//6)+1))
        cx,cy=Transformer.from_crs(4326,epsg,always_xy=True).transform(lon,lat);cx=round(cx/25)*25;cy=round(cy/25)*25
        transform=from_origin(cx-h,cy+h,25,25);height=np.full((n,n),-9999,dtype='float32');owner=np.zeros((n,n),dtype='uint16')
        result['actual_provider']=cfg.get('actual_providers',{}).get(ident,row['provider'])
        if ident in cfg.get('assets',{}):
            assets=cfg['assets'][ident]
        elif provider.startswith('US3DEP'):
            catalog=read(B/'district_public_catalogues_20261110/out'/(ident+'.json'));assert not catalog.get('error') and not catalog.get('exceededTransferLimit')
            fine=[f['attributes'] for f in catalog['features'] if f['attributes'].get('DEM_Type')==1 and 0<float(f['attributes'].get('LowPS',999))<25 and str(f['attributes'].get('URL','')).startswith('https://')]
            seamless=[f for f in fine if '/13/TIFF/' in f['URL']]
            selected=seamless if seamless else fine
            selected.sort(key=lambda f:(float(f['LowPS']),f['OBJECTID']))
            assets=[dict(url=f['URL'],catalogue_attributes=f) for f in selected]
        elif provider=='ARCTICDEM':
            catalog=read(B/'district_native_catalogues_20261110/out'/ident/'out/response.txt');assert not any(l.get('rel')=='next' for l in catalog.get('links',[]))
            assets=[dict(url=f['assets']['dem']['href'],stac_id=f['id'],stac_properties={k:v for k,v in f['properties'].items() if k!='pgc:component_list'}) for f in catalog['features']]
        elif provider=='WALES':
            assets=[dict(url='https://dmwproductionblob.blob.core.windows.net/cogs/lidar/wales_dtm_32bit_cog.tif',source_metadata='district_secondary_metadata_20261110/out/wales_lidar')]
        else:assets=cfg['assets'][ident]
        assert assets and len(assets)<1000
        result['complete_request_set']=True
        # Each retained source file keeps its own metadata and contribution mask.
        with rasterio.Env(GDAL_CACHEMAX=128*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='30',GDAL_HTTP_CONNECTTIMEOUT='10',GDAL_HTTP_MAX_RETRY='0',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif,.tiff',GTIFF_POINT_GEO_IGNORE='FALSE'):
            for si,asset in enumerate(assets,1):
                if time.monotonic()+45>deadline:
                    result['complete_request_set']=False
                    result['unattempted_source_files']=assets[si-1:]
                    break
                url=asset['url'];assert url.startswith('https://')
                try:
                    with rasterio.open('/vsicurl/'+url) as native:
                        assert native.count==1 and np.dtype(native.dtypes[0]).kind in 'fiu','Numeric elevation band required'
                        assert np.dtype(native.dtypes[0]).kind!='u' or (np.dtype(native.dtypes[0]).itemsize>=2 and native.scales==(1.0,) and native.offsets==(0.0,)), 'Unsigned elevation needs unscaled numeric source'
                        step=max(map(abs,native.res))*(111320 if native.crs.is_geographic else 1)
                        assert 0<step<25,('Native source is not finer than target',step)
                        ovs=native.overviews(1);choices=[(i,v) for i,v in enumerate(ovs) if step*v<=24]
                        oi,factor=choices[-1] if choices else (None,1)
                        meta=dict(asset,native_crs=native.crs.to_wkt(),native_shape=[native.height,native.width],native_transform=list(native.transform),native_tags=native.tags(),native_step_upper_m=step,overview_factors=ovs,used_overview_factor=factor,effective_step_upper_m=step*factor)
                    options={} if oi is None else dict(overview_level=oi)
                    with rasterio.open('/vsicurl/'+url,**options) as src,WarpedVRT(src,crs=f'EPSG:{epsg}',transform=transform,height=n,width=n,resampling=Resampling.average,nodata=-9999,dtype='float32',warp_mem_limit=128) as vrt:
                        # The source coordinate frame and nodata are preserved by GDAL.
                        a=vrt.read(1);good=np.isfinite(a)&(a!=-9999)
                        factor=asset.get('vertical_unit_to_metres',1.0)
                        if factor!=1.0:
                            assert factor==0.001 and url=='https://catalogue.ceh.ac.uk/datastore/eidchub/34443359-64c0-4909-9f27-bb5d47f1153f/merged_engwal_dtm.tif'
                            assert src.dtypes[0]=='int32' and src.scales==(1.0,) and src.offsets==(0.0,)
                            assert asset.get('unit_evidence'), 'Explicit published unit evidence required'
                            a[good]*=factor
                            meta['vertical_unit_conversion']=dict(from_unit='millimetre',to_unit='metre',factor=factor,evidence=asset['unit_evidence'])
                        assert not np.any(good&((a<-15000)|(a>10000))),'Invalid numeric elevations'
                        take=good&(owner==0);height[take]=a[take];owner[take]=si
                        meta.update(contributed_cells=int(take.sum()),valid_cells=int(good.sum()),readback_shape=list(src.shape),readback_res=list(src.res))
                    result['source_files'].append(meta)
                except Exception as exc:
                    result['source_files'].append(dict(asset,failure=str(exc)))
        valid=owner!=0;assert np.any(valid),'No valid source cells retained'
        dest=OUT/(ident+'.tif')
        with rasterio.open(dest,'w',driver='GTiff',width=n,height=n,count=1,dtype='float32',crs=f'EPSG:{epsg}',transform=transform,nodata=-9999,compress='deflate',predictor=3,tiled=True) as ds:ds.write(height,1)
        with dest.open('r+b') as f:f.flush();os.fsync(f.fileno())
        with rasterio.open(dest) as ds:
            assert ds.crs.to_epsg()==epsg and ds.res==(25,25)
            assert np.array_equal(ds.read(1),height),'Saved elevation changed'
        np.savez_compressed(OUT/(ident+'_support.npz'),source_index=owner)
        result.update(status='NUMERIC_SAMPLE_RETAINED_NOT_QUALIFIED',grid=str(dest.relative_to(ROOT)),grid_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),epsg=epsg,spacing_m=25,shape=[n,n],valid_cells=int(valid.sum()),total_cells=n*n,approved_half_km=half,context_half_km=h/1000,height_min=float(height[valid].min()),height_max=float(height[valid].max()),height_std=float(height[valid].std()),
                      limitations=['Native originals remain provider-hosted; URLs and retained metadata identify them. The actual window is retained at 25 m.',
                      'Finer-than-25 m overview support is explicit; overview construction and source seams still need qualification.',
                      'First valid contributor wins overlaps; no height fitting, datum adjustment, canopy correction or copied-terrain composition.',
                      'No mask or image confirmation and no bank admission is implied. Small-island completeness needs shoreline screening.'])
    except Exception as exc:result.update(status='FAILED_OR_PARTIAL_SOURCE_READ',failure=str(exc));(WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    result['seconds']=time.monotonic()-started;save(OUT/(ident+'.READBACK.json'),result);results.append(result)
    if time.monotonic()+80>deadline:break
save(OUT/'REPORT.json',dict(results=results,unattempted=[i for i in cfg['ids'] if i not in {r['id'] for r in results}],layouts=0,terrain_attempts=0))
