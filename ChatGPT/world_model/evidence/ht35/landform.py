"""Fine drained landforms for 22/53 and exposed northern drainage. All coordinates are metric."""
import sys
from pathlib import Path
import numpy as np
from numba import njit
from scipy import ndimage
from scipy.spatial import cKDTree
EVIDENCE=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(EVIDENCE/'hh35'))
from form import neighbors,drainage,eased
from continuous_streams import river_tree
from realism import gradnoise,rock,raw_grade


@njit
def contribution(pos,ids,starts,vectors,squared,z0,dz,width,depth,head,wchange,dchange,hchange,active,rough,glacial,resistance):
    """Evaluate continuous bed and banks on true Hermite segments, with zero incision at initiation."""
    n=len(pos);out=np.zeros(n);nearest=np.zeros(n)
    for p in range(n):
        best=1.e30;mind=1.e30
        hill=active[p];broken=rough[p]*(1.-hill);ice=glacial[p]*(1.-hill)
        for k in ids:
            a=pos[p,0]-starts[k,0];b=pos[p,1]-starts[k,1]
            t=min(1.,max(0.,(a*vectors[k,0]+b*vectors[k,1])/squared[k]))
            a-=t*vectors[k,0];b-=t*vectors[k,1]
            d=np.sqrt(a*a+b*b);w=width[k]+t*wchange[k];ex=depth[k]+t*dchange[k];form=head[k]+t*hchange[k]
            mind=min(mind,d)
            # A positive lower bound skips irrelevant channels without clipping any valley.
            bed=z0[k]+t*dz[k]
            if bed+min(.65*d,45.)>best:continue
            gentle=1.15*d+2.1*np.log1p((d/.82)**1.55)
            valley=13.*d+12.*np.log1p((d/.72)**1.75)
            sides=hill*88.*np.tanh(valley/88.)+(1.-hill)*gentle
            sides+=broken*68.*np.tanh((8.*d+4.4*np.log1p((d/.7)**2))/68.)
            # Exposed ice-scoured ground grades from a low interfluve/drain to a concave bedrock shoulder.
            sides+=ice*76.*np.tanh((9.*d+5.2*d*d)/76.)
            highbank=ex*(-np.expm1(-min(64.,(d/max(w,.001))**1.72)))
            initiation=9.5*(1.-form)*np.log1p((d/.44)**2)
            changed=bed+resistance[p]*sides+(hill+.60*broken+.40*ice)*(highbank+initiation)
            best=min(best,changed)
        out[p]=best;nearest[p]=mind
    return out,nearest


def fine_fields(p,marine,hill_grid,rough_grid,ice_grid,base,coast,step,box,h,w,choose,chart_datum=0.):
    loc=p-box[:2];hill_share=hill_grid[tuple(loc.T)]
    bg=base[tuple(loc.T)]-chart_datum
    A,B,za,zb,values,far,proof=river_tree(p,marine,hill_share,step,bg)
    mid=(A+B)*.5;tree=cKDTree(mid);v=B-A;v2=np.sum(v*v,axis=1)
    w0=values[:,3];d0=values[:,4];s0=values[:,2]
    W=far[:,3]-w0;D=far[:,4]-d0;H=far[:,2]-s0
    rr,cc=np.indices((h,w));rr=(rr+.5)/h-.5;cc=(cc+.5)/w-.5
    z=np.empty((len(choose),h,w));lower=np.empty_like(z)
    change=(zb-za)
    for k,source in enumerate(choose):
        q=p[source]
        if marine[source]:z[k]=lower[k]=0.;continue
        y=(q[0]+rr)*step[0];x=(q[1]+cc)*step[1]
        ty=loc[source,0]+rr;tx=loc[source,1]+cc
        def get(field,offset=0.):
            return ndimage.map_coordinates(field,[ty,tx],order=1)-offset
        hills=get(hill_grid);broken=get(rough_grid);ice=get(ice_grid);bg0=get(base,chart_datum);shore=get(coast)
        # Bend the low-gradient divides and bedrock while tapering coordinate distortion at each stream.
        probe=np.column_stack((y.ravel(),x.ravel()))
        distance=tree.query(probe)[0].reshape((h,w))
        deformation=eased((distance-.12)/1.20)
        yy=y+deformation*(.43*gradnoise(y,x,4.4,.51,162)+.18*gradnoise(y,x,1.9,-.75,473))
        xx=x+deformation*(.51*gradnoise(y,x,5.26,-.88,321)+.22*gradnoise(y,x,1.85,.59,236))
        points=np.column_stack((yy.ravel(),xx.ravel()))
        res=np.clip(1.+.46*gradnoise(y,x,4.2,-.25,765,1.41)+.15*gradnoise(y,x,1.9,.75,531),.70,1.32)
        near=float(distance.max())
        ids=np.asarray(tree.query_ball_point(q*step,near+.55*np.linalg.norm(step)+3.85),dtype=np.int64)
        potential,closest=contribution(points,ids,A,v,v2,za,change,w0,d0,s0,W,D,H,hills.ravel(),broken.ravel(),ice.ravel(),res.ravel())
        texture=(.038+.23*hills+.28*broken+.31*ice)*rock(y,x)
        texture+=(.7+1.9*hills+1.8*ice)*gradnoise(y,x,.53,-.56,851)
        val=potential.reshape((h,w))+eased(closest.reshape((h,w))/.95)*texture
        excess=np.maximum(0.,val-bg0-65.)
        val-=hills*(excess-29.*np.tanh(excess/29.))
        lo=np.maximum(.006,(bg0-99.4)*hills-.25)
        fade=eased(shore/2.2)
        z[k]=np.maximum(.008,np.maximum(lo,val*fade))
        lower[k]=lo
    return z,lower,proof,(A,B,za+chart_datum,zb+chart_datum,values,far)
