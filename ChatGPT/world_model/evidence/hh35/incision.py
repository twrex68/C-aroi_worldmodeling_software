"""Route fine-scale incision out of closed basins before grading the alluvial valleys."""
import numpy as np
from numba import njit
from scipy import ndimage

from form import drainage
from hills import MOVES,walk
from realism import coarse_field,raw_grade


@njit
def breach_paths(terrain,lower,surface,receiver,sea,adj,ns,ew):
    n,h,w=terrain.shape
    z=terrain.copy().ravel();bed=z.copy();low=lower.ravel()
    order=np.argsort(surface.ravel())
    for i in range(len(order)-1,-1,-1):
        flat=order[i];k,rem=divmod(flat,h*w);r,c=divmod(rem,w)
        code=receiver[k,r,c]
        if code==0:continue
        a,b=MOVES[code-1]
        j,u,v=walk(k,r,c,a,b,adj,h,w)
        down=(j*h+u)*w+v
        if sea[j]:continue
        falling=bed[flat]-.000038*np.hypot(a*ns,b*(ew[k]+ew[j])*.5)
        bed[down]=max(low[down],min(bed[down],falling))
    return (z-bed).reshape((n,h,w))


def widen(mark,coords,ns,ew):
    h,w=mark.shape[1:];lookup={tuple(q):i for i,q in enumerate(coords)}
    result=np.zeros_like(mark);halo=int(np.ceil(4600./min(ns,ew.min())))
    for group in np.unique(coords//14,axis=0):
        ids=np.flatnonzero(((coords//14)==group).all(axis=1))
        lo=coords[ids].min(axis=0)*[h,w]-halo;hi=(coords[ids].max(axis=0)+1)*[h,w]+halo
        grid=np.zeros(hi-lo,np.float32)
        for row in range(lo[0]//h,(hi[0]-1)//h+1):
            for col in range(lo[1]//w,(hi[1]-1)//w+1):
                k=lookup.get((row,col))
                if k is None:continue
                y,x=np.array([row*h,col*w])-lo
                t,l=max(0,y),max(0,x);b,q=min(len(grid),y+h),min(grid.shape[1],x+w)
                grid[t:b,l:q]=mark[k,t-y:b-y,l-x:q-x]
        amount=np.zeros_like(grid);upper=float(grid.max())
        for a,b in zip([0.,.35,.8,1.7,3.2,5.2,8.2,12.,17.,23.,30.,39.,49.,61.,75.,91.,109.,129.,151.],
                       [.35,.8,1.7,3.2,5.2,8.2,12.,17.,23.,30.,39.,49.,61.,75.,91.,109.,129.,151.,201.]):
            if upper<=a:break
            end=min(upper,b);active=grid>(a+.15*(end-a))
            if not active.any():continue
            dist=ndimage.distance_transform_edt(~active,sampling=(ns,ew[ids].mean()))
            width=min(1250.,155.+17.*(a+b)*.5)
            amount+=(end-a)*np.exp(-(dist/width)**2)
        amount=ndimage.gaussian_filter(amount,1.5)
        # Retain the actual cut at a spill crest. Rounded continuous sides extend hundreds of metres from it.
        amount=np.maximum(amount,grid)
        for k in ids:
            y,x=coords[k]*[h,w]-lo;result[k]=amount[y:y+h,x:x+w]
    return result


def dissect(potential,lower,marine,adj,coords,ns,ew,upper):
    mesh,context=coarse_field(potential,lower,marine,adj,coords,ns,ew)
    target=np.minimum(upper,np.maximum(lower,mesh))
    target[marine]=0.
    process=[dict(irregular_mesh=context)]
    for step in range(3):
        surface=raw_grade(target,lower,marine,adj,ns,ew)
        code,_,_=drainage(surface,marine,adj,ns,ew,False)
        cuts=breach_paths(target,lower,surface,code,marine,adj,ns,ew)
        smooth=widen(cuts,coords,ns,ew)
        process.append(dict(pass_number=step+1,filled_over_one_m=int(np.sum(surface-target>1.)),
                     maximum_depth_m=float(cuts.max()),maximum_rounded_cut_m=float(smooth.max())))
        target=np.maximum(lower,target-smooth);target[marine]=0.
    surface=raw_grade(target,lower,marine,adj,ns,ew)
    process.append(dict(final_filled_over_one_m=int(np.sum(surface-target>1.))))
    return surface,process
