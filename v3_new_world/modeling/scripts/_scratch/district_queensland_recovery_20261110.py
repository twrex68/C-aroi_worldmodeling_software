"""Acquire actual 25 m numeric source samples from approved ArcGIS providers.
REUSE CHECK: Iowa's corrected geometry query, locked raster IDs, raw-GIS
importer and independent GeoTIFF readback. No shading, terrain fit or admission.
"""
from pathlib import Path
import hashlib,json,math,os,subprocess,sys,time,zipfile,traceback
from urllib.parse import urlencode,urlsplit
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
OUT=ROOT/cfg['campaign']/'out';OUT.mkdir();WORK=OUT.with_name('work');WORK.mkdir()
deadline=time.monotonic()+cfg['worker_seconds']
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,j):
    with p.open('x',encoding='utf-8') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fetch(name,url,per=16*2**20):
    prior=B/'district_queensland_samples_20261110/out'/name;pm=prior/'manifest.json';can_reuse=pm.exists()
    if name.endswith('_export'):
        dm=prior.with_name(name.removesuffix('_export')+'_dem')/'manifest.json';can_reuse=can_reuse and dm.exists() and read(dm).get('download_complete',False)
    if can_reuse:
        m=read(pm)
        if m.get('download_complete'):
            assert m['assets'][0]['url']==url;archive=prior/'raw_gis_assets.zip'
            with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==m['archive_sha256']
            with zipfile.ZipFile(archive) as z:data=z.read(m['assets'][0]['member'])
            assert hashlib.sha256(data).hexdigest()==m['assets'][0]['sha256']
            save(OUT/(name+'.REUSED.json'),dict(manifest=str(pm.relative_to(ROOT)),manifest_sha256=hashlib.sha256(pm.read_bytes()).hexdigest(),archive_sha256=m['archive_sha256']))
            m['_retained_archive']=str(archive.relative_to(ROOT));return data,m
    left=min(120,int(deadline-time.monotonic()-40))
    if left<40:raise TimeoutError('Campaign deadline')
    cat=OUT/(name+'.catalog.json');dest=OUT/name
    save(cat,dict(purpose='raw-gis-discovery',max_download_bytes=per,max_asset_bytes=per,assets=[dict(id=name,url=url)]))
    with (WORK/(name+'.log')).open('x') as log:
        p=subprocess.run([sys.executable,'-B',str(ROOT/'v3_new_world/modeling/scripts/c1_etopo_windows_v10.py'),'--raw-gis-catalog',str(cat),'--out',str(dest),'--budget-seconds',str(left),'--raw-windows-https','--raw-response-evidence'],stdout=log,stderr=log)
    m=read(dest/'manifest.json')
    if p.returncode or not m['download_complete']:raise RuntimeError(dict(request=name,failure=m.get('failure')))
    with zipfile.ZipFile(dest/'raw_gis_assets.zip') as z:data=z.read(m['assets'][0]['member'])
    assert hashlib.sha256(data).hexdigest()==m['assets'][0]['sha256']
    m['_retained_archive']=str((dest/'raw_gis_assets.zip').relative_to(ROOT))
    return data,m

rows={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
results=[]
for ident in cfg['ids']:
    row=rows[ident];result=dict(id=ident,bank=row['bank'],provider=row['provider'],qualified=False)
    try:
        lat,lon=row['centre_latlon'];half=row['approved_half_km'] or (40 if row['bank'].startswith('small-') else 20)
        context=half*1.3
        bbox=[lon-context/(111.32*math.cos(math.radians(lat))),lat-context/111.1,lon+context/(111.32*math.cos(math.radians(lat))),lat+context/111.1]
        provider=row['provider'].split()[0]
        if provider.startswith('US3DEP'):
            service='https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer'
            catalog=read(B/'district_public_catalogues_20261110/out'/(ident+'.json'))
        else:
            service={'ELVIS':'https://spatial-img.information.qld.gov.au/arcgis/rest/services/Elevation/DEM_TimeSeries_AllUsers/ImageServer','ARCTICDEM':'https://overlord.pgc.umn.edu/arcgis/rest/services/elevation/pgc_arcticdem_mosaics_latest/ImageServer','KARTV':'https://hoydedata.no/arcgis/rest/services/DTM/ImageServer','DEMNAS':'https://geoservices.big.go.id/raster/rest/services/DEMNAS/DEM_Indonesia/ImageServer'}[provider]
            if ident in cfg.get('catalogue_bindings',{}):
                binding=cfg['catalogue_bindings'][ident];raw=(ROOT/binding['path']).read_bytes()
                assert hashlib.sha256(raw).hexdigest()==binding['sha256']
                catalog=json.loads(raw);result['retained_catalogue']=binding
            else:
                query=dict(geometry=','.join(map(str,bbox)),geometryType='esriGeometryEnvelope',inSR='4326',spatialRel='esriSpatialRelIntersects',where='Category=1',outFields='*',returnGeometry='true',outSR='4326',f='json')
                raw,_=fetch(ident+'_catalogue',service+'/query?'+urlencode(query));catalog=json.loads(raw)
        assert not catalog.get('error') and not catalog.get('exceededTransferLimit'),catalog.get('error','Catalogue pagination required')
        feats=[{k.lower():v for k,v in f['attributes'].items()} for f in catalog['features']]
        if provider=='ELVIS':
            feats=[dict(f,lowps=f['res_value']) for f in feats if f.get('category')==1 and f.get('product_type')==8 and f.get('res_type')==1 and 0<float(f.get('res_value',999))<=1 and 'lidar' in str(f.get('title','')).lower()]
            result['actual_provider']='Queensland government lidar DEM service, fine lidar raster IDs locked; ELVIS roster source'
        scale=111320 if provider=='DEMNAS' else 1
        fine=[f for f in feats if f.get('lowps') is not None and 0<float(f['lowps'])*scale<25]
        if cfg.get('source_selection')=='documented_fine_product':
            if provider.startswith('US3DEP'):
                fine=[f for f in fine if '/13/TIFF/' in str(f.get('url',''))]
            elif provider=='KARTV':fine=[f for f in fine if float(f['lowps'])==10]
        result['source_selection']=cfg.get('source_selection','available_fine_rasters')
        result['source_pixel_units']='degrees' if provider=='DEMNAS' else 'metres'
        if provider.startswith('US3DEP'):fine=[f for f in fine if f.get('dem_type')==1]
        assert fine,'No fine numeric source raster in approved footprint'
        fine.sort(key=lambda f:(float(f['lowps']),f['objectid']))
        ids=[f['objectid'] for f in fine];assert len(ids)<=1000,'Catalogue lock needs bounded subdivision'
        epsg=(32600 if lat>=0 else 32700)+min(60,max(1,int((lon+180)//6)+1))
        tx=Transformer.from_crs(4326,epsg,always_xy=True);cx,cy=tx.transform(lon,lat)
        cx=round(cx/25)*25;cy=round(cy/25)*25;h=round(context*1000/25)*25;n=round(2*h/25)
        mosaic=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST'),separators=(',',':'))
        grid=[]
        for iy,y0 in enumerate(range(0,n,cfg.get('block_pixels',2048))):
            for ix,x0 in enumerate(range(0,n,cfg.get('block_pixels',2048))):
                nx=min(cfg.get('block_pixels',2048),n-x0);ny=min(cfg.get('block_pixels',2048),n-y0)
                tile_bbox=[cx-h+x0*25,cy+h-(y0+ny)*25,cx-h+(x0+nx)*25,cy+h-y0*25]
                query=dict(bbox=','.join(map(str,tile_bbox)),bboxSR=epsg,imageSR=epsg,size=f'{nx},{ny}',format='tiff',pixelType='F32',interpolation='RSP_BilinearInterpolation',renderingRule=json.dumps(dict(rasterFunction='None')),adjustAspectRatio='false',f='json',mosaicRule=mosaic)
                token=f'{ident}_{iy}_{ix}'
                raw,_=fetch(token+'_export',service+'/exportImage?'+urlencode(query));export=json.loads(raw)
                assert 'href' in export and urlsplit(export['href']).netloc==urlsplit(service).netloc,export
                data,manifest=fetch(token+'_dem',export['href'],96*2**20)
                with MemoryFile(data) as mem,mem.open() as ds:
                    assert ds.count==1 and ds.width==nx and ds.height==ny,(ds.count,ds.width,ds.height)
                    assert ds.crs.to_epsg()==epsg,ds.crs
                    assert np.allclose(tuple(ds.bounds),tile_bbox,rtol=0,atol=0.01),ds.bounds
                    assert np.allclose(ds.res,(25,25),rtol=0,atol=1e-6),ds.res
                    arr=ds.read(1,masked=True);valid=arr.compressed();valid=valid[np.isfinite(valid)]
                    assert len(valid),'Empty numeric elevation response'
                    assert float(valid.min())>-15000 and float(valid.max())<10000,'Numeric range invalid'
                    grid.append(dict(tile=token,archive=manifest['_retained_archive'],archive_sha256=manifest['archive_sha256'],member=manifest['assets'][0]['member'],sha256=manifest['assets'][0]['sha256'],bounds=tile_bbox,shape=[ny,nx],epsg=epsg,spacing_m=25,valid_cells=len(valid),total_cells=nx*ny,height_min=float(valid.min()),height_max=float(valid.max()),height_std=float(valid.std()),nodata=ds.nodata))
        result.update(status='NUMERIC_SAMPLES_ACQUIRED_NOT_QUALIFIED',tiles=grid,approved_half_km=half,context_half_km=context,
            source_rasters=fine,valid_cells=sum(t['valid_cells'] for t in grid),total_cells=n*n,
            limitations=['Service export uses bilinear interpolation at retained 25 m; source pixels are finer, native originals remain provider-hosted.',
                        'No exclusion cuts, source admission, morphological acceptance or physical datum conversion.',
                        'DSM vegetation, water substitution, vertical datum and imagery still require qualification.',
                        'Small-island rectangle is a coverage probe; whole-island completeness still needs shoreline verification.'])
    except Exception as exc:
        result.update(status='ACQUISITION_OR_READBACK_FAILED',failure=str(exc))
        (WORK/(ident+'_failure.txt')).write_text(traceback.format_exc(),encoding='utf-8')
    save(OUT/(ident+'.READBACK.json'),result);results.append(result)
    if time.monotonic()+80>deadline:break
save(OUT/'REPORT.json',dict(status='SOURCE_SAMPLE_CAMPAIGN',results=results,unattempted=[x for x in cfg['ids'] if x not in {r['id'] for r in results}],layouts=0,terrain_attempts=0))
