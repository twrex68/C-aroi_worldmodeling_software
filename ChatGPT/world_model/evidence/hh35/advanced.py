"""Generate the signed 19/63 hill country and real adjoining ground to a true marine contact at 50 m."""
import os
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.wa33.common import dispatch,write
from world_model.evidence.ro28.region import km,sphere
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from form import collector,drainage,neighbors,raw_land,saddle_smoothing

HERE=Path(__file__).resolve().parent
RADIUS=10512070.


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    if load_json(HERE/'fixtures_r1/out/FIXTURES.json')['status']!='PASS':raise RuntimeError('Finite-window relief proof required')
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    path=HERE/'survey_r1/out/GEOGRAPHY.npz';survey=load_json(path.with_name('SURVEY.json'))
    assert file_identity(path)==survey['packet']
    with np.load(path) as f:
        box=f['bbox'];dry=f['dry'];sea=f['marine'];signed=f['signed'];share=f['hill_share']
        background=f['background'];dist=f['coast_km'];spacing=f['step_km'];course=f['course']
    declared.require_inside('lp',box.tolist(),root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM)
    active=dry|sea
    rr=np.argwhere(active);coords=rr+box[:2]
    ns0,ew0=tr.step_km(float(tr.latlon(coords[:,0].max()+.5,coords[0,1])[0]))
    h,w=np.ceil(np.array([ns0,ew0])*1000/50.).astype(int)
    if h%2==0:h+=1
    if w%2==0:w+=1
    lat,lon=map(float,tr.latlon(0,0));lat1,lon1=map(float,tr.latlon(1,1))
    dy=(lat-lat1)/h;dx=(lon1-lon)/w
    ns=RADIUS*np.radians(dy);ew=RADIUS*np.cos(np.radians(lat-(lat-lat1)*coords[:,0]))*np.radians(dx)
    marine=sea[tuple(rr.T)];ruled=signed[tuple(rr.T)]
    assert max(ns,ew.max())<=50.001
    curved,head,s=collector(course,spacing,background,box[:2]);tree=cKDTree(curved)
    nb=neighbors(coords)
    shape=(len(coords),h,w)
    pot=np.empty(shape);lower=np.empty(shape)
    gy,gx=np.indices((h,w),dtype=np.float64)
    gy=(gy+.5)/h-.5;gx=(gx+.5)/w-.5
    for first in range(0,len(coords),48):
        ix=slice(first,first+48)
        r,c=np.broadcast_arrays(rr[ix,0,None,None]+gy,rr[ix,1,None,None]+gx)
        q=[r,c]
        base=ndimage.map_coordinates(background,q,order=1,mode='nearest')
        coast=ndimage.map_coordinates(dist,q,order=1,mode='nearest')
        mix=ndimage.map_coordinates(share,q,order=1,mode='nearest')
        y=(r+box[0])*spacing[0];x=(c+box[1])*spacing[1]
        pot[ix],lower[ix]=raw_land(y,x,base,coast,mix,curved,head,s,tree)
    pot[marine]=lower[marine]=0.
    from incision import dissect
    upper=np.maximum(pot+20.,lower+199.)
    upper[ruled]=lower[ruled]+199.5
    z,cuts=dissect(pot,lower,marine,nb,coords,ns,ew,upper)
    assert np.isfinite(z).all() and np.all(z[marine]==0.) and np.all(z[~marine]>0.)
    direction,area,_=drainage(z,marine,nb,ns,ew,True)
    assert (direction[~marine]>0).all() and (direction[marine]==0).all()
    dry_area=ns*ew[~marine].sum()*h*w
    assert abs(area[marine].sum()-dry_area)/dry_area<1.e-10
    file=args.out/'TERRAIN.npz'
    np.savez_compressed(file,coords=coords,marine=marine,ruled=ruled,height=z,codes=direction,
                        lat=lat,lon=lon,dy=dy,dx=dx,subdivision=[h,w])
    base50=np.empty((int(ruled.sum()),h,w))
    for k,row in enumerate(rr[ruled]):
        y,x=np.broadcast_arrays(row[0]+gy,row[1]+gx)
        base50[k]=ndimage.map_coordinates(background,[y,x],order=1,mode='nearest')
    residual=z[ruled]-base50
    assert np.min(residual)>=-100.001 and np.max(residual)<=100.001,(residual.min(),residual.max())
    native_mean=background[tuple(rr.T)]
    delta=z[ruled].mean(axis=(1,2))-native_mean[ruled]
    heightchange=z[~marine]-pot[~marine]
    write(args.out/'TERRAIN.json',dict(status='PASS',packed=file_identity(file),geography=survey['packet'],registry=declared.record()['registry_sha256'],
          subdivision=[int(h),int(w)],max_cell_m=max(float(ns),float(ew.max())),signed_dry=int(ruled.sum()*h*w),
          total_dry=int((~marine).sum()*h*w),native_marine_coordinates=coords[marine].tolist(),
          physical_ruling='D-111 hill country and +/-100 m R19 regional relief',course_km=float(s[-1]),
          all_surface_runoff_reaches_marine_m2=float(area[marine].sum()),area_conservation_error_m2=float(area[marine].sum()-dry_area),
          saddle_treatment=cuts,final_minus_initial_p01_p50_p99_m=np.percentile(heightchange,[1,50,99]).tolist(),
          signed_native_mean_minus_reference_p01_p50_p99_m=np.percentile(delta,[1,50,99]).tolist(),
          signed_height_residual_m=[float(residual.min()),float(residual.max())],
          area_km2=float(dry_area/1.e6),signed_area_km2=float(ew[ruled].sum()*ns*h*w/1.e6),
          visual_scope='Generated D-111 hill country and its adjoining alluvial valley. Author detail reference is FV32.'))
if __name__=='__main__':dispatch(main)
