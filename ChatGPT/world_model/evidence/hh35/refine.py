"""Grade broad level hill-country floors through sinuously varying alluvial slopes and recheck all flow."""
import heapq
import os
from pathlib import Path

import numpy as np
from numba import njit
from scipy import ndimage
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from form import drainage,neighbors
from hills import MOVES,walk
from realism import gradnoise,raw_grade

HERE=Path(__file__).resolve().parent

@njit
def physical_grade(old,grade,marine,adj,ns,ew):
    n,h,w=old.shape
    final=np.full_like(old,np.inf)
    q=[(0.,0)];q.pop()
    for k in range(n):
        if marine[k]:
            for y in range(h):
                for x in range(w):
                    final[k,y,x]=0.;heapq.heappush(q,(0.,(k*h+y)*w+x))
    while q:
        level,flat=heapq.heappop(q);k,rem=divmod(flat,h*w);y,x=divmod(rem,w)
        if level!=final[k,y,x]:continue
        for a,b in MOVES:
            j,v,u=walk(k,y,x,a,b,adj,h,w)
            if j<0 or marine[j]:continue
            dist=np.hypot(a*ns,b*.5*(ew[k]+ew[j]))
            z=max(old[j,v,u],level+dist*.5*(grade[j,v,u]+grade[k,y,x]))
            if z<final[j,v,u]:
                final[j,v,u]=z;heapq.heappush(q,(z,(j*h+v)*w+u))
    return final


def regional_smooth(data,p,ns,ew):
    h,w=data.shape[1:];halo=45
    lookup={tuple(pt):i for i,pt in enumerate(p)}
    result=np.empty_like(data)
    for group in np.unique(p//15,axis=0):
        ids=np.flatnonzero(((p//15)==group).all(axis=1))
        lo=p[ids].min(axis=0)*[h,w]-halo;hi=(p[ids].max(axis=0)+1)*[h,w]+halo
        block=np.zeros(hi-lo);weight=np.zeros_like(block)
        for r in range(lo[0]//h,(hi[0]-1)//h+1):
            for c in range(lo[1]//w,(hi[1]-1)//w+1):
                k=lookup.get((r,c))
                if k is None:continue
                a,b=np.array([r*h,c*w])-lo
                yl,xl=max(0,a),max(0,b);yu,xu=min(len(block),a+h),min(block.shape[1],b+w)
                block[yl:yu,xl:xu]=data[k,yl-a:yu-a,xl-b:xu-b]
                weight[yl:yu,xl:xu]=1.
        sigma=(285./ns,285./ew[ids].mean())
        smoothed=ndimage.gaussian_filter(block,sigma)/np.maximum(.00001,ndimage.gaussian_filter(weight,sigma))
        for k in ids:
            a,b=p[k]*[h,w]-lo
            result[k]=smoothed[a:a+h,b:b+w]
    return result


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    pub=load_json(HERE/'export_r1/out/PUBLISHED.json');store=Path(load_json(POLICY)['destination'])
    manifest=load_json(store/pub['release']['manifest'])
    arc=next(store/name for name in manifest['files'] if name.endswith('terrain-and-drainage.npz'))
    state=load_json(HERE/'carve_r1/out/TERRAIN.json');assert file_identity(arc)==state['packed']
    with np.load(arc) as f:
        packet={k:f[k] for k in f.files};p=packet['coords'];z=packet['height'];marine=packet['marine'];signed=packet['ruled']
        lat,dy,dx=map(float,(f['lat'],f['dy'],f['dx']))
    with np.load(HERE/'survey_r1/out/GEOGRAPHY.npz') as f:
        loc=p-f['bbox'][:2];membership=f['hill_share'];base=f['background'];step=f['step_km']
    declared.require_inside('lp',[*p.min(axis=0).tolist(),*(p.max(axis=0)+1).tolist()],root=Path(os.environ['CEAROI_ROOT']))
    h,w=z.shape[1:];ns=10512070*np.radians(dy);ew=10512070*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    adj=neighbors(p);g=np.empty_like(z);alluvium=np.empty_like(z);regional=np.empty_like(z)
    ym,xm=np.indices((h,w));ym=(ym+.5)/h-.5;xm=(xm+.5)/w-.5
    for start in range(0,len(p),64):
        sl=slice(start,start+64);r,c=np.broadcast_arrays(loc[sl,0,None,None]+ym,loc[sl,1,None,None]+xm)
        y=(p[sl,0,None,None]+ym)*step[0];x=(p[sl,1,None,None]+xm)*step[1]
        hill=ndimage.map_coordinates(membership,[r,c],order=1)
        regional[sl]=ndimage.map_coordinates(base,[r,c],order=1)
        # Vary local valley-bed inclination independently of the downhill neighbourhood.
        # The long, low coastal reach retains its original hydraulic fall.
        bend=gradnoise(y,x,4.1,-.8,756,1.26)
        large=gradnoise(y,x,6.2,.37,409)
        field=.0020+.0019*bend+.0013*gradnoise(y+2.5*large,x,1.85,-.46,671)+.0005*large
        g[sl]=.00002+hill*np.clip(field,.00028,.0048)
        gy,gx=np.gradient(z[sl],axis=(1,2))
        old_gradient=np.hypot(gy/ns,gx/ew[sl,None,None])
        # A broad filled floor carries gently rolling alluvium. The neighbouring unfilled hill remains intact.
        valley=1.-np.clip((old_gradient-.00045)/.009,0.,1.)
        alluvium[sl]=hill*valley*(4.0*gradnoise(y+1.1*bend,x,1.73,-.45,810,1.46)+
            2.35*gradnoise(y+1.1*bend,x,.78,.73,364)+.76*gradnoise(y,x,.32,-.93,761)+
            .22*gradnoise(y,x,.155,.63,815))
    more=physical_grade(z,g,marine,adj,ns,ew)-z
    # Use the terrain-guided fall as a local valley correction. Compress long cumulative
    # elevations smoothly so one distant ocean exit cannot lift the regional hill mean.
    corrected=regional_smooth(5.5*np.log1p(more/5.5),p,ns,ew)
    strength=np.clip(corrected/.85,0,1)
    # Retain the short physical relief of original ground at the outside of each lowland.
    target=z+corrected+alluvium*strength
    target[marine]=0.
    target[signed]=np.minimum(regional[signed]+99.8,np.maximum(regional[signed]-99.8,target[signed]))
    lower=np.maximum(.004,z-1.5);lower[marine]=0.
    final=raw_grade(target,lower,marine,adj,ns,ew)
    residual=final[signed]-regional[signed]
    assert residual.min()>=-100.001 and residual.max()<=100.001,(residual.min(),residual.max())
    codes,area,_=drainage(final,marine,adj,ns,ew,True)
    assert np.all(codes[~marine]>0) and np.all(final[marine]==0.)
    total=ns*ew[~marine].sum()*h*w
    assert abs(area[marine].sum()-total)<total*1.e-10
    packet['height']=final;packet['codes']=codes
    dst=args.out/'TERRAIN.npz';np.savez_compressed(dst,**packet)
    state.update(packed=file_identity(dst),signed_height_residual_m=[float(residual.min()),float(residual.max())],
                 all_surface_runoff_reaches_marine_m2=float(area[marine].sum()),area_conservation_error_m2=float(area[marine].sum()-total),
                 alluvial_gradation=dict(source=pub['release']['manifest'],changed_by_more_than_1m=int(np.sum(abs(final-z)>1)),
                  signed_adjustment_p10_p50_p90_m=np.percentile((final-z)[signed],[10,50,90]).tolist(),
                  maximum_change_m=float(np.max(abs(final-z))),remaining_signed_filled_over_one_m=int(np.sum((final-target)[signed]>1))))
    write(args.out/'TERRAIN.json',state)
if __name__=='__main__':dispatch(main)
