"""Retained landscape packages with class masks separate from context.
REUSE CHECK: qualification_screen registration, Uruguay's combined source and
registered aerial cache, and Spain's exact-phase overlapping strips. No new
source, image request, height interpolation, classification or admission.
"""
from pathlib import Path
import argparse, hashlib, json, sys, traceback
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject, Resampling, transform_bounds
from scipy.ndimage import binary_erosion, label

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
approval_path=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';approval=read(approval_path)
rows=[]
def bound(path,digest):
    p=Path(path);p=p if p.is_absolute() else R/p
    assert sha(p)==digest,(str(p),digest)
    return p
def identity(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def raster(p):
    with rasterio.open(p) as ds:return ds.read(1),ds.read_masks(1)>0,ds.transform,ds.crs
def largest_rectangle(valid):
    # Search complete 1 km cells, then verify selected full-resolution pixels.
    ny,nx=valid.shape[0]//40,valid.shape[1]//40
    coarse=valid[:ny*40,:nx*40].reshape(ny,40,nx,40).all(axis=(1,3))
    heights=np.zeros(nx,int);best=(0,0,0,0,0)
    for y,row in enumerate(coarse):
        heights=np.where(row,heights+1,0);stack=[]
        for x in range(nx+1):
            h=int(heights[x]) if x<nx else 0;left=x
            while stack and stack[-1][1]>h:
                start,old=stack.pop();area=old*(x-start)
                if area>best[0]:best=(area,y-old+1,y+1,start,x)
                left=start
            if not stack or stack[-1][1]<h:stack.append((left,h))
    area,y0,y1,x0,x1=best
    assert valid[y0*40:y1*40,x0*40:x1*40].all()
    return dict(area_km2=int(area),bbox_yxyx=[y0*40,y1*40,x0*40,x1*40],search_grid_m=1000)
def package(name,z,valid,t,crs,photo,coverage,inputs,photo_label,notes,focus=None):
    assert t.a==25 and t.e==-25 and t.b==t.d==0
    assert z.shape==valid.shape==coverage.shape and photo.shape==(*z.shape,3)
    assert np.isfinite(z[valid]).all()
    old=np.zeros(z.shape,np.uint8);frame_records=[]
    for frame in approval['registered_frames']:
        if frame['source_id']!=name:continue
        p=bound(frame['mask_path'],frame['mask_sha256'])
        with np.load(p) as f:mask=f[frame['mask_key']].astype('uint8')
        dest=np.zeros(z.shape,np.uint8)
        reproject(mask,dest,src_transform=Affine(*frame['transform'][:6]),src_crs=frame['crs_wkt'],
            dst_transform=t,dst_crs=crs,resampling=Resampling.nearest,num_threads=1)
        old|=dest;frame_records.append(dict(frame_id=frame['frame_id'],mask=identity(p),key=frame['mask_key']))
    old=old.astype(bool);safe=binary_erosion(valid,np.ones((3,3),bool))
    gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
    stats={}
    for role,mask in [('numeric_landscape',safe),('historical_fit_mask',safe&old),('outside_historical_fit_mask',safe&~old)]:
        stats[role]=dict(cells=int(mask.sum()),height_p02_p50_p98_m=np.percentile(z[mask],[2,50,98]).tolist() if mask.any() else None,
            slope_p05_p50_p95_deg=np.percentile(slope[mask],[5,50,95]).tolist() if mask.any() else None)
    groups,n=label(valid,np.ones((3,3),bool));counts=np.bincount(groups.ravel());counts[0]=0
    rect=largest_rectangle(valid);h,w=z.shape
    path=O/(name+'.npz');np.savez_compressed(path,height_m=z,valid=valid,photo=photo,
        image_coverage=coverage,historical_fit_mask=old)
    with np.load(path) as saved:
        assert np.array_equal(saved['height_m'],z) and np.array_equal(saved['valid'],valid)
        assert np.array_equal(saved['photo'],photo) and np.array_equal(saved['image_coverage'],coverage)
    row=dict(id=name,path=path.relative_to(R).as_posix(),sha256=sha(path),shape=[h,w],transform=list(t),crs_wkt=crs.to_wkt(),
        bbox_wgs84=list(transform_bounds(crs,'EPSG:4326',t.c,t.f-h*25,t.c+w*25,t.f,densify_pts=21)),
        nominal_rectangle_km2=h*w/1600,numeric_km2=int(valid.sum())/1600,missing_km2=int((~valid).sum())/1600,
        largest_numeric_component_km2=int(counts.max())/1600,numeric_components=n,
        image_supported_numeric_km2=int((valid&coverage).sum())/1600,
        historical_mask_in_frame_km2=int(old.sum())/1600,largest_complete_rectangle=rect,
        focus_bbox_yxyx=focus,metrics=stats,inputs=inputs,mask_inputs=frame_records,
        imagery=photo_label,notes=notes,representative_sample_qualified=False,new_admission_km2=0)
    rows.append(row);(O/'REPORT.json').write_text(json.dumps(dict(status='LANDSCAPE_CONTEXT_REVIEW_NOT_ADMISSION',
        sources=rows,approval=identity(approval_path),layouts=0,terrain_attempts=0),indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:row[k] for k in ('id','numeric_km2','image_supported_numeric_km2','largest_complete_rectangle')}),flush=True)

# Southland: full mixed landscape; the southern 20 km is a focus for review.
screen_path=B/'qualification_screen_20261110/out/READBACK.json';screen=read(screen_path)
nz=next(r for r in screen['references'] if r['id']=='nz_southland_downs')
p=bound(nz['grid'],nz['grid_sha256']);cache=bound(nz['cache'],nz['cache_sha256'])
with np.load(p) as f:z=f['height_m']
with np.load(cache) as f:rgba=f['photo_rgba'];photo=rgba[:3].transpose(1,2,0);coverage=rgba[3]==255
package(nz['id'],z,np.isfinite(z),Affine(*nz['transform'][:6]),rasterio.crs.CRS.from_wkt(nz['crs_wkt']),photo,coverage,
    [identity(p),identity(cache),identity(screen_path)],'NASA WELD 2000, 30 m source imagery',
    ['Mixed Hokonui hills, rolling apron and alluvial plains; not all A1.','The US-only relief envelope is a screen, not a global district definition.','Southern focus is 50 x 20 km = 1000 km2 of mixed context, not qualified A1 area.'],[1200,2000,0,2000])

# Uruguay: actual retained terrain and its separately registered aerial imagery.
qpath=B/'district_qualification_capacity_r2_20261111/out/REPORT.json';q=read(qpath)['references'][0]
p=bound(q['grid'],q['grid_sha256']);z,valid,t,crs=raster(p)
ipath=B/'uruguay_final_mask_r2_20261111/out/REPORT.json';ir=read(ipath)
cache=bound(B/'uruguay_final_mask_r2_20261111/out/registered_imagery.npz',ir['registered_imagery_sha256'])
assert list(t)==ir['transform']
with np.load(cache) as f:rgba=f['photo'];photo=rgba[:3].transpose(1,2,0);coverage=rgba[3]==255
package('uruguay_lomadas',z,valid,t,crs,photo,coverage,[identity(p),identity(cache),identity(qpath),identity(ipath)],
    'IDE Uruguay 2017-2018 aerial mosaic, requested 5 m',
    ['Grey gaps are missing source, not flat terrain.','Plantations, roads, ponds and works remain separately screened; no prior exclusions are waived.','Complete-rectangle search is a conservative 1 km lattice diagnostic, not the definition of a valid landscape.'])

# Spain: exact original 30 km grid plus matching 10 km southern context.
central_path=B/'spain_review_screen_20261111/out/REPORT.json';central=read(central_path)['results']
south_path=B/'a1_gap_strips_20261111/out/REPORT.json';south=read(south_path)['sources']
cache_path=B/'a1_strip_screen_20261112/out/REPORT.json';cached=read(cache_path)['results']
for name in ('campina_cordoba','campina_guadalete'):
    centre=next(r for r in central if r['id']==name);src=centre['source'];southrow=next(r for r in south if r['id']==name)
    p=bound(src['path'],src['sha256']);sp=bound(southrow['dem_path'],southrow['dem_sha256'])
    z0,v0,t,crs=raster(p);zs,vs,ts,cs=raster(sp);assert crs==cs and t.a==ts.a==25 and t.e==ts.e==-25
    cc=round((t.c-ts.c)/25);rr=round((t.f-ts.f)/25);overlap=z0.shape[0]-rr
    assert overlap>0 and np.array_equal(z0[rr:,:],zs[:overlap,cc:cc+1200])
    assert np.array_equal(v0[rr:,:],vs[:overlap,cc:cc+1200])
    z=np.concatenate([z0,zs[overlap:,cc:cc+1200]],axis=0);valid=np.concatenate([v0,vs[overlap:,cc:cc+1200]],axis=0)
    cp=bound(centre['cache'],centre['cache_sha256']);sc=next(r for r in cached if r['source']==name and r['kind']=='south');scp=bound(sc['cache'],sc['cache_sha256'])
    with np.load(cp) as f:photo0=f['photo'];cov0=f['coverage']
    with np.load(scp) as f:photos=f['photo'];covs=f['coverage']
    photo=np.concatenate([photo0,photos[overlap:,cc:cc+1200]],axis=0);coverage=np.concatenate([cov0,covs[overlap:,cc:cc+1200]],axis=0)
    assert z.shape==(1600,1200)
    package(name,z,valid,t,crs,photo,coverage,[identity(p),identity(sp),identity(cp),identity(scp),identity(central_path),identity(south_path),identity(cache_path)],
        'PNOA2013' if name.endswith('cordoba') else 'PNOA2016',
        ['30 x 40 km retained landscape, not a new source or a new acquisition.','First-coverage LiDAR DTM delivered as integer metres; local absolute accuracy unmeasured.','Orchards, settlement, altered drainage and source-water semantics need role-specific review.'])
