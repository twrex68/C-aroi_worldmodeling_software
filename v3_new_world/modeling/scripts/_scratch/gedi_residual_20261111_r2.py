"""Configured USGS pairing with explicit cross-datum diagnostic status.

REUSE CHECK: extend gedi_residual_20261111 coordinate/support checks; reuse
gedi_pairing_crops_20261111_r2 native WorldCover reads and saved crop custody.
USGS source registration and masks come from the accepted qualification bank.
No source correction, fitted offset, uncertainty weight or terrain is produced.
"""
from pathlib import Path
import argparse, hashlib, json, math, os, sys, traceback, warnings
ap=argparse.ArgumentParser(); ap.add_argument('--out',required=True); a=ap.parse_args()
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'; O=Path(a.out)
O.with_name('work').mkdir(); O.mkdir(); sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
os.environ['GDAL_CURL_CA_BUNDLE']='C:/Users/Zakalwe/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/certifi/cacert.pem'
os.environ['PROJ_NETWORK']='OFF'
import numpy as np
import rasterio
from rasterio.windows import Window, from_bounds, transform as window_transform
from rasterio.transform import Affine
from scipy.ndimage import map_coordinates
from pyproj import Transformer, network
from pyproj.transformer import TransformerGroup, AreaOfInterest
network.set_network_enabled(False)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
ir=read(B/'gedi_batches_intake_r2_20261111/out/REPORT.json'); cfg=read(Path(ir['config_path']))
sources=read(B/'qualification_screen_20261110/out/READBACK.json')['references']
approval=read(B/'qualification_confirmation_20261110/APPROVAL.json'); maskpath=Path(approval['mask_path']); assert sha(maskpath)==approval['mask_sha256']
results=[]
for spec,batch in zip(cfg['batches'],ir['batches'],strict=True):
    slug=spec['slug']; row=dict(slug=slug,status='STARTED',calibrated=False)
    try:
        meta=next(x for x in sources if x['id'].startswith(slug+'_')); grid=Path(meta['grid']); assert sha(grid)==meta['grid_sha256']
        with np.load(grid) as f:z=f['height_m'].astype(float)
        with np.load(maskpath) as f:accepted=f[meta['id']+'_proposed']
        assert z.shape==accepted.shape==(2000,2000) and np.isfinite(z).all()
        p=Path(batch['extracted_path']); assert sha(p)==batch['extracted_sha256']
        with np.load(p) as f:d={k:f[k] for k in f.files}
        w,s,e,n=spec['bbox_wsen']; lat,lon=meta['centre_latlon']; la=math.floor(lat/3)*3; lo=math.floor(lon/3)*3
        tile=f'{"N" if la>=0 else "S"}{abs(la):02d}{"E" if lo>=0 else "W"}{abs(lo):03d}'
        url=f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif'
        lcpath=O/(slug+'_worldcover_native.tif')
        with rasterio.Env(GDAL_CACHEMAX=32*2**20,GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',GDAL_HTTP_TIMEOUT='6',GDAL_HTTP_CONNECTTIMEOUT='4',GDAL_HTTP_MAX_RETRY='0'):
            with rasterio.open('/vsicurl/'+url) as ds:
                assert ds.crs.to_epsg()==4326 and ds.count==1 and ds.res[0]<.0001
                win=from_bounds(w,s,e,n,ds.transform); x0=math.floor(win.col_off)-4; y0=math.floor(win.row_off)-4; x1=math.ceil(win.col_off+win.width)+4; y1=math.ceil(win.row_off+win.height)+4
                assert 0<=x0<x1<=ds.width and 0<=y0<y1<=ds.height and (x1-x0)*(y1-y0)<7_000_000
                window=Window(x0,y0,x1-x0,y1-y0); cover=ds.read(1,window=window); cv=ds.read_masks(1,window=window)!=0; lt=window_transform(window,ds.transform)
                lcmeta=dict(url=url,source_shape=list(ds.shape),source_transform=list(ds.transform),crop_window=[x0,y0,x1-x0,y1-y0],native_overviews=ds.overviews(1),read_support='Native pixels, no out_shape',tags=ds.tags(),path=str(lcpath))
                profile=dict(driver='GTiff',width=cover.shape[1],height=cover.shape[0],count=1,dtype='uint8',crs=ds.crs,transform=lt,compress='deflate',nodata=0)
        with rasterio.open(lcpath,'w',**profile) as dst:dst.write(np.where(cv,cover,0).astype('uint8'),1)
        lcmeta['sha256']=sha(lcpath)
        with warnings.catch_warnings(record=True) as caught:
            group=TransformerGroup('EPSG:4269+5703','EPSG:9518',always_xy=True,allow_ballpark=False,area_of_interest=AreaOfInterest(w,s,e,n))
        datum=dict(source_candidate='NAD83 + NAVD88',target_candidate='WGS84 + EGM2008',best_available=group.best_available,available=[dict(description=t.description,accuracy_m=t.accuracy) for t in group.transformers],missing_grids=sorted({g.short_name for op in group.unavailable_operations for g in op.grids if not g.available}),warnings=[str(v.message) for v in caught],applied=False,reason='A candidate-operation probe does not resolve actual source realization/epoch or GEDI tide convention.')
        t=Affine(*meta['transform'][:6]); x,y=Transformer.from_crs(4326,meta['crs_wkt'],always_xy=True).transform(d['lon_lowestmode'],d['lat_lowestmode']); cf,rf=(~t)*(x,y); c=np.floor(cf).astype(int); r=np.floor(rf).astype(int)
        cc,rr=(~lt)*(d['lon_lowestmode'],d['lat_lowestmode']); ci=np.floor(cc).astype(int); ri=np.floor(rr).astype(int)
        assert ((r>=1)&(r<z.shape[0]-1)&(c>=1)&(c<z.shape[1]-1)).all()
        assert ((ri>=1)&(ri<cover.shape[0]-1)&(ci>=1)&(ci<cover.shape[1]-1)).all()
        maskhood=np.stack([accepted[r+dy,c+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
        lchood=np.stack([cover[ri+dy,ci+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
        cvhood=np.stack([cv[ri+dy,ci+dx] for dy in [-1,0,1] for dx in [-1,0,1]])
        sourceok=maskhood.all(axis=0); land=cvhood.all(axis=0)&~np.isin(lchood,[0,50,80,90,95]).any(axis=0)
        classes=cover[ri,ci]; homogeneous=(lchood==classes).all(axis=0)
        paired=d['quality_screen']&sourceok&land; strict=d['conservative_screen']&sourceok&land
        terrain=map_coordinates(z,np.vstack([rf-.5,cf-.5]),order=1,prefilter=False); cell=z[r,c]
        raw_delta=terrain-d['ground_egm2008_tidefree']; hold=d['holdout']; orbit=d['orbit']
        blocks=np.column_stack([np.floor(x/5000).astype(int),np.floor(y/5000).astype(int)])
        def stats(mask):
            vals=raw_delta[mask]; med=float(np.median(vals)) if len(vals) else None
            return dict(shots=len(vals),orbits=len(np.unique(orbit[mask])),raw_cross_datum_median_m=med,raw_cross_datum_p95_abs_m=float(np.percentile(abs(vals),95)) if len(vals) else None,raw_cross_datum_nmad_m=float(1.4826*np.median(abs(vals-med))) if len(vals) else None)
        def split(mask):return {name:stats(mask&select) for name,select in [('all',np.ones(len(mask),bool)),('development',~hold),('holdout',hold)]}
        bycover={str(int(v)):dict(all_neighbors=split(paired&(classes==v)),homogeneous_neighbors=split(paired&(classes==v)&homogeneous)) for v in np.unique(classes[paired])}
        devblocks=set(map(tuple,blocks[paired&~hold])); valblocks=set(map(tuple,blocks[paired&hold]))
        out=O/(slug+'_pairs.npz'); np.savez_compressed(out,shot_number=d['shot_number'],orbit=orbit,holdout=hold,row=r,col=c,landcover_row=ri,landcover_col=ci,source_accepted_3x3=sourceok,mapped_land_3x3=land,homogeneous_cover_3x3=homogeneous,landcover=classes,dem_cell_navd88=cell,dem_bilinear_navd88=terrain,ground_egm2008_tidefree=d['ground_egm2008_tidefree'],raw_cross_datum_delta=raw_delta,paired=paired,conservative_paired=strict,blocks_5km=blocks)
        row.update(status='PAIRED_DIAGNOSTIC_DATUM_UNRESOLVED',source=meta,source_mask_path=str(maskpath),source_mask_sha256=approval['mask_sha256'],intake_path=str(p),intake_sha256=batch['extracted_sha256'],landcover=lcmeta,datum=datum,input_quality_shots=int(d['quality_screen'].sum()),after_accepted_support=int((d['quality_screen']&sourceok).sum()),paired=split(paired),conservative_paired=split(strict),by_cover=bycover,development_blocks=len(devblocks),holdout_blocks=len(valblocks),shared_development_holdout_blocks=len(devblocks&valblocks),p95_cell_vs_bilinear_m=float(np.percentile(abs(cell[paired]-terrain[paired]),95)) if paired.any() else None,output=str(out),output_sha256=sha(out),correction_applied=False)
    except Exception as exc:
        row.update(status='FAILED_OR_PARTIAL',error=str(exc)); (O.with_name('work')/(slug+'.log')).write_text(traceback.format_exc(),encoding='utf-8')
    results.append(row); save(O/'REPORT.json',dict(results=results,source_admission=False,fitted_offsets=False,applied_weights=False,layouts=0,terrain_attempts=0))
assert all(r['status']=='PAIRED_DIAGNOSTIC_DATUM_UNRESOLVED' for r in results)
