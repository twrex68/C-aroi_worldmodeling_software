"""Round hill divides and bend free hillsides above the new curved drainage network."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from form import drainage,eased,neighbors
from realism import gradnoise,rock,raw_grade

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    previous=HERE/'refine_r9/out/TERRAIN.json';state=load_json(previous);source=previous.with_name('TERRAIN.npz')
    assert file_identity(source)==state['packed']
    with np.load(source) as f:packet={k:f[k] for k in f.files}
    p=packet['coords'];z=packet['height'];sea=packet['marine'];signed=packet['ruled']
    with np.load(HERE/'survey_r1/out/GEOGRAPHY.npz') as f:
        box=f['bbox'];hill=f['hill_share'];bg=f['background'];step=f['step_km']
    declared.require_inside('lp',box.tolist(),root=root)
    h,w=z.shape[1:];lat,dy,dx=map(float,[packet['lat'],packet['dy'],packet['dx']])
    ns=10512070*np.radians(dy);ew=10512070*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    lookup={tuple(c):i for i,c in enumerate(p)};pos=p-box[:2]
    from scipy.spatial import cKDTree
    from continuous_streams import river_tree
    membership_native=hill[tuple(pos.T)]
    A,B,za,zb,starts,ends,proof=river_tree(p,sea,membership_native,step,bg[tuple(pos.T)])
    assert proof==state['saddle_treatment'][0]['area_scaled_tributaries']
    axis=cKDTree((A+B)*.5)
    selected=membership_native>.0001
    output=z.copy();regional=np.zeros_like(z);lower=np.maximum(.004,z-55.)
    gy,gx=np.indices((h,w));yy=(gy+.5)/h-.5;xx=(gx+.5)/w-.5;halo=95
    for group in np.unique(p[selected]//12,axis=0):
        ids=np.flatnonzero(((p//12)==group).all(axis=1)&selected)
        lo=p[ids].min(axis=0)*[h,w]-halo;hi=(p[ids].max(axis=0)+1)*[h,w]+halo
        grid=np.empty(hi-lo);valid=np.zeros(grid.shape,bool)
        for row in range(lo[0]//h,(hi[0]-1)//h+1):
            for col in range(lo[1]//w,(hi[1]-1)//w+1):
                k=lookup.get((row,col))
                if k is None:continue
                y,x=np.array([row*h,col*w])-lo
                top,left=max(0,y),max(0,x);bottom,right=min(len(grid),y+h),min(grid.shape[1],x+w)
                grid[top:bottom,left:right]=z[k,top-y:bottom-y,left-x:right-x]
                valid[top:bottom,left:right]=True
        near=ndimage.distance_transform_edt(~valid,return_distances=False,return_indices=True);grid=grid[tuple(near)]
        nsig=430./ns;esig=430./ew[ids].mean()
        shoulder=.16*ndimage.gaussian_filter(grid,(nsig*.47,esig*.47))+.84*ndimage.gaussian_filter(grid,(nsig,esig))
        basin=ndimage.gaussian_filter(grid,(nsig*2.,esig*2.))
        for k in ids:
            if sea[k]:continue
            sy,sx=p[k]*[h,w]-lo;iy=sy+gy;ix=sx+gx
            y=(p[k,0]+yy)*step[0];x=(p[k,1]+xx)*step[1]
            ty=pos[k,0]+yy;tx=pos[k,1]+xx
            membership=ndimage.map_coordinates(hill,[ty,tx],order=1)
            points=np.column_stack((y.ravel(),x.ravel()))
            # Every nearby reach gets its own continuous protection function. Taking their
            # lower envelope keeps the rounding continuous where unequal neighbours approach.
            candidates=axis.query_ball_point(p[k]*step,4.8)
            free_flat=np.ones(len(points))
            for first in range(0,len(candidates),48):
                nearby=np.asarray(candidates[first:first+48])
                a=A[nearby];d=B[nearby]-a;delta=points[:,None,:]-a[None,:,:]
                along=np.clip(np.sum(delta*d,axis=2)/np.sum(d*d,axis=1),0,1)
                distance=np.linalg.norm(delta-along[:,:,None]*d[None,:,:],axis=2)
                width=starts[nearby,3]+along*(ends[nearby,3]-starts[nearby,3])
                protected=np.clip(width*.43,.018,.22)
                share=eased((distance-protected)/(.68+1.2*width))
                free_flat=np.minimum(free_flat,share.min(axis=1))
            free=free_flat.reshape((h,w))
            free*=membership
            regional[k]=ndimage.map_coordinates(bg,[ty,tx],order=1)
            # A continuous geographic deformation bends both banks and divides.
            # Its amplitude fades as the surrounding plain takes over.
            dy_km=.91*gradnoise(y,x,4.4,.51,162)+.51*gradnoise(y,x,1.64,-.75,473)+.13*gradnoise(y,x,.71,.42,568)
            dx_km=1.07*gradnoise(y,x,5.26,-.88,321)+.64*gradnoise(y,x,1.85,.59,236)+.17*gradnoise(y,x,.71,-.65,573)
            uv=[iy+free*dy_km*1000/ns,ix+free*dx_km*1000/ew[k]]
            smooth=ndimage.map_coordinates(shoulder,uv,order=1)
            regional_valley=ndimage.map_coordinates(basin,uv,order=1)
            tpi=smooth-regional_valley
            exposed=.22+.78*eased((tpi+8.)/16.)
            granular=(.29*rock(y,x)+5.4*gradnoise(y,x,1.9,.93,578,1.45)+2.3*gradnoise(y,x,.7,-.39,851)+
                      .72*gradnoise(y,x,.31,.73,538)+.2*gradnoise(y,x,.154,.49,876))
            changed=smooth+granular*exposed
            output[k]=z[k]+free*(changed-z[k])
            if signed[k]:
                output[k]=np.maximum(regional[k]-99.8,np.minimum(regional[k]+99.8,output[k]))
                lower[k]=np.maximum(.004,regional[k]-99.9)
    output[sea]=lower[sea]=0.
    adj=neighbors(p)
    final=raw_grade(output,lower,sea,adj,ns,ew);code,area,_=drainage(final,sea,adj,ns,ew,True)
    assert np.all(code[~sea]>0) and np.all(final[sea]==0.)
    residual=final[signed]-regional[signed];assert residual.min()>=-100.001 and residual.max()<=100.001
    total=ns*ew[~sea].sum()*h*w;assert abs(area[sea].sum()-total)<total*1.e-10
    packet['height']=final;packet['codes']=code;dst=args.out/'TERRAIN.npz';np.savez_compressed(dst,**packet)
    state.update(packed=file_identity(dst),signed_height_residual_m=[float(residual.min()),float(residual.max())],
            all_surface_runoff_reaches_marine_m2=float(area[sea].sum()),area_conservation_error_m2=float(area[sea].sum()-total),
            rounded_divides=dict(source=file_identity(previous),protected_thalweg_radius_range_m=[18.,220.],bank_rounding_transition='680 m plus 1.2 predicted half-widths',signed_abs_change_p10_p50_p90_m=np.percentile(abs(final-z)[signed],[10,50,90]).tolist(),
            final_signed_fill_over_1m=int(np.sum((final-output)[signed]>1.)),final_all_fill_over_1m=int(np.sum(final-output>1.))))
    write(args.out/'TERRAIN.json',state)
if __name__=='__main__':dispatch(main)
