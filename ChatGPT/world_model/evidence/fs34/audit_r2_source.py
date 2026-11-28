"""Classify the exact signed controls within the 48 withheld halo and core windows."""
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fa33'))
import numpy as np
import rasterio
from rasterio.transform import from_origin
from scipy import ndimage as nd

from build import SIZE,HALO,PITCH,NO,STORE,MASTER,HERE,previous
from fine import FineGeography
from sites import save,dispatch,signed_profiles
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

def rectangle_distance(pts,rect):
    """Minimum Euclidean distance from a polyline to a closed axis-aligned rectangle."""
    left,bottom,right,top=rect
    a=pts[:-1];b=pts[1:];delta=b-a
    lo=np.broadcast_to([left,bottom],a.shape);hi=np.broadcast_to([right,top],a.shape)
    stationary=np.abs(delta)<1.e-12
    d=np.where(stationary,1.,delta)
    t0=(lo-a)/d;t1=(hi-a)/d
    near=np.where(stationary,-np.inf,np.minimum(t0,t1));far=np.where(stationary,np.inf,np.maximum(t0,t1))
    spans=(np.maximum(0,near.max(axis=1))<=np.minimum(1,far.min(axis=1)))&(~np.any(stationary&((a<lo)|(a>hi)),axis=1))
    if spans.any():return 0.
    gap=np.maximum(0,np.maximum([left,bottom]-pts,pts-[right,top]))
    best=np.min(np.sum(gap**2,axis=1));length=np.sum(delta**2,axis=1)
    for corner in ([left,bottom],[left,top],[right,bottom],[right,top]):
        t=np.clip(np.sum((corner-a)*delta,axis=1)/np.maximum(length,1.e-15),0,1)
        best=min(best,float(np.min(np.sum((corner-(a+t[:,None]*delta))**2,axis=1))))
    return float(np.sqrt(best))

def run(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    p=signed_profiles();geo=FineGeography(root,p)
    held=np.array([i in geo.denied for i in range(len(p['feature_id']))])
    tail=(p['feature_id'][p['root_index']]=='LP_trunk_795')
    special=held|tail|(p['stage_m']!=0)|(p['status']!=0)
    candidates=np.flatnonzero(special)
    xa,ya,xb,yb=geo.bounds[candidates].T;rad=geo.width[candidates]*.75+1900.
    sites=load_json(HERE/'eligibility_r2/out/ELIGIBILITY.json')['sites']
    sites=[r for r in sites if r['status'] not in ('Built','Passes ordinary marine construction screen')]
    query={tuple(r['tile']):r for r in load_json(HERE/'sites_r2/out/SITES.json')['queue']}
    records=[]
    span=SIZE+2*HALO
    with rasterio.Env(GDAL_CACHEMAX=96*1024*1024,GDAL_MAX_DATASET_POOL_SIZE='24'),rasterio.open(STORE/MASTER) as ds:
        for rec in sites:
            by,bx=rec['tile'];x=(bx*SIZE-HALO)*PITCH;y=-(by*SIZE-HALO)*PITCH
            aff=from_origin(x,y,PITCH,PITCH)
            extent=(x,y-span*PITCH,x+span*PITCH,y)
            core=(x+HALO*PITCH,y-(HALO+SIZE)*PITCH,x+(HALO+SIZE)*PITCH,y-HALO*PITCH)
            col=previous(ds,aff,(span,span))
            dry=(col[0]!=NO)&(col[1]==NO)
            reg=(col[1]!=NO)&(col[1]!=0)
            c=np.s_[HALO:HALO+SIZE,HALO:HALO+SIZE]
            lines=[]
            ix=candidates[(xa-rad<=extent[2])&(xb+rad>=x)&(ya-rad<=y)&(yb+rad>=extent[1])]
            for i in ix:
                lo,hi=p['feature_offsets'][i:i+2]
                pts=list(zip(geo.xx[lo:hi],geo.yy[lo:hi]))
                if len(pts)<2:continue
                line=np.asarray(pts)
                lines.append(dict(feature=str(p['feature_id'][i]),slot=int(i),tail=bool(tail[i]),canonical=bool(held[i]),
                    status=int(p['status'][i]),stage=float(p['stage_m'][i]),radius=float(geo.width[i]*.75+1900.),
                    halo_distance=float(rectangle_distance(line,extent)),core_distance=float(rectangle_distance(line,core))))
            # Preserve the exact fractional revised-mouth rectangles, freshwater and cargo controls separately.
            from chart import inverse
            rr,cc=np.indices((span,span));xx=x+(cc+.5)*PITCH;yy=y-(rr+.5)*PITCH
            lat,lon=inverse(-yy/PITCH,xx/PITCH);ny=(lat-geo.origin[0])/geo.step[0];nx=(lon-geo.origin[1])/geo.step[1]
            iy=np.rint(ny).astype(int);ix=np.rint(nx).astype(int)
            masks={'fresh':(geo.lake[iy,ix]>0)|np.isin(geo.cls[iy,ix],[2,3]),'cargo':np.isin(iy*8192+ix,geo.cargo)}
            for n,(y0,x0,y1,x1) in enumerate(geo.special,1):
                masks['opening_'+str(n)]=(ny>=y0)&(ny<=y1)&(nx>=x0)&(nx<=x1)
            contact={name:[int(mask.sum()),int(mask[c].sum())] for name,mask in masks.items()}
            dist=nd.distance_transform_edt(~dry)*50. if dry.any() else np.full(dry.shape,1e7)
            exact=[r for r in lines if r['halo_distance']<=r['radius']]
            record=dict(**rec,branch=query[(by,bx)]['branch'],parent=query[(by,bx)]['parent'],
                exact_axes=exact,bounding_axes=len(lines),native_halo_core=contact,
                dry_halo=int(dry.sum()),dry_core=int(dry[c].sum()),nearest_dry_to_core_m=float(dist[c].min()) if dry.any() else None,
                nonmarine_stages_halo=np.unique(col[1,reg]).tolist(),
                nonmarine_stages_core=np.unique(col[1,c[0],c[1]][reg[c]]).tolist())
            records.append(record)
    save(a.out/'DOMAINS.json',dict(status='PASS',registry=declared.record()['registry_sha256'],count=len(records),records=records))
if __name__=='__main__':
    dispatch(run)
