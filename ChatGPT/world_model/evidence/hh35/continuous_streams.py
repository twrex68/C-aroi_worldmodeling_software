"""Build curved tributary valleys on irregular supports linked to the actual open ocean."""
import numpy as np
from scipy import ndimage
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay,cKDTree
from form import eased
from realism import gradnoise,rock


def river_tree(p,marine,hill,spacing,regional):
    lo=p.min(axis=0);size=p.max(axis=0)-lo+1
    owner=np.full(size,-1,int);owner[tuple((p-lo).T)]=np.arange(len(p))
    rng=np.random.default_rng(2101963)
    corners=np.array([[-.25,-.25],[-.25,.25],[.25,-.25],[.25,.25]])
    loc=(p[:,None,:]+corners+rng.uniform(-.19,.19,(len(p),4,2))).reshape(-1,2)
    xy=loc*spacing
    triang=Delaunay(xy).simplices
    edges=np.unique(np.sort(np.concatenate([triang[:,[0,1]],triang[:,[0,2]],triang[:,[1,2]]]),axis=1),axis=0)
    a,b=edges.T;delta=xy[b]-xy[a];length=np.hypot(*delta.T)
    keep=length<2.45
    for f in (.15,.38,.61,.84):
        cells=np.floor(loc[a]*(1-f)+loc[b]*f+.5).astype(int)-lo
        keep&=owner[tuple(cells.T)]>=0
    a,b,length=a[keep],b[keep],length[keep]
    mid=(xy[a]+xy[b])*.5;y,x=mid.T
    resistance=np.exp(1.05*gradnoise(y,x,6.3,.61,77)+.66*gradnoise(y,x,2.8,-.54,291)+.37*gradnoise(y,x,14.5,-.9,55))
    # Irregular edges follow regional weaknesses, linking every source physically to the mapped sea.
    n=len(loc);sea=np.repeat(marine,4);seeds=np.flatnonzero(sea)
    weights=length*resistance
    graph=csr_matrix((np.r_[weights,weights,np.full(len(seeds),1.e-9)],(np.r_[a,b,np.full(len(seeds),n)],np.r_[b,a,seeds])),shape=(n+1,n+1))
    cost,parent=dijkstra(graph,directed=True,indices=n,return_predecessors=True)
    assert np.isfinite(cost).all()
    parent=parent[:n];parent[sea]=-1
    order=np.argsort(cost[:n]);chain=np.zeros(n);area=np.full(n,np.prod(spacing)*.25)
    for k in order:
        j=parent[k]
        if j>=0:chain[k]=chain[j]+np.linalg.norm(xy[k]-xy[j])
    for k in order[::-1]:
        j=parent[k]
        if j>=0:area[j]+=area[k]
    initiation=2.3+1.45*gradnoise(xy[:,0],xy[:,1],11.6,.34,635)+.7*gradnoise(xy[:,0],xy[:,1],3.9,-.75,773)
    marked=area>np.clip(initiation,1.55,3.5);marked[sea]=True
    for k in order[::-1]:
        if marked[k] and parent[k]>=0:marked[parent[k]]=True
    upstream=np.zeros(n)
    for k in order[::-1]:
        if marked[k] and parent[k]>=0:
            j=parent[k];upstream[j]=max(upstream[j],upstream[k]+np.linalg.norm(xy[k]-xy[j]))
    # Direction at a junction follows its largest contributing branch. Smaller tributaries join tangentially.
    upper=np.full(n,-1,int)
    for k in np.flatnonzero(marked&~sea):
        j=parent[k]
        if upper[j]<0 or area[k]>area[upper[j]]:upper[j]=k
    gate=float(np.min(chain[np.repeat(hill,4)>.97]))
    at_gate=float(np.median(regional[hill>.97]))-34.
    def bed(dist):
        return np.where(dist<=gate,at_gate*dist/gate,at_gate+68.*np.tanh(.62*(dist-gate)/68.))
    def unit(v):
        return v/max(1.e-9,np.linalg.norm(v))
    taper_km=np.clip(2.45+1.75*gradnoise(xy[:,0],xy[:,1],7.2,.83,159),1.3,3.7)
    developed=eased(upstream/taper_km)
    half_width=(.050+.10*np.power(area,.295))*(.09+.91*developed)
    incision=(2.1+8.8*np.log1p(area/11.3))*developed
    incision=44.*np.tanh(incision/44.)
    incipient=1.-developed
    local_hills=np.repeat(hill,4)
    node_bed=np.maximum(0.,bed(chain)+incipient*local_hills*(27.5+5.8*gradnoise(xy[:,0],xy[:,1],5.6,.41,891))
                        -.57*incision*local_hills)
    node_bed[sea]=0.
    for k in order:
        if parent[k]>=0:
            length_km=np.linalg.norm(xy[k]-xy[parent[k]])
            node_bed[k]=max(node_bed[k],node_bed[parent[k]]+.022*length_km)
    aa=[];bb=[];za=[];zb=[];left=[];right=[]
    class_values=np.column_stack((area,upstream,developed,half_width,incision))

    for k in np.flatnonzero(marked&~sea):
        j=parent[k];d=xy[j]-xy[k];L=np.linalg.norm(d);direct=unit(d);perp=direct[::-1]*[1.,-1.]
        v0=unit(direct+unit(xy[k]-xy[upper[k]])) if upper[k]>=0 else direct
        v1=unit(direct+unit(xy[parent[j]]-xy[j])) if parent[j]>=0 else direct
        t=np.linspace(0,1,max(3,int(np.ceil(L/.13))+1));u=t[:,None]
        curve=(2*u**3-3*u**2+1)*xy[k]+(u**3-2*u**2+u)*L*v0+(-2*u**3+3*u**2)*xy[j]+(u**3-u**2)*L*v1
        curve+=perp[None,:]*L*.11*np.sin(k*13.419)*np.sin(np.pi*u)**2
        stage=node_bed[k]+t*(node_bed[j]-node_bed[k])
        u=t[:,None];values=class_values[k]+u*(class_values[j]-class_values[k])
        left.extend(values[:-1]);right.extend(values[1:])
        aa.extend(curve[:-1]);bb.extend(curve[1:]);za.extend(stage[:-1]);zb.extend(stage[1:])
    A=np.asarray(aa);B=np.asarray(bb);Z=np.asarray(za);Zend=np.asarray(zb)
    return A,B,Z,Zend,np.asarray(left),np.asarray(right),dict(irregular_supports=n,channels=int((marked&~sea).sum()),river_curve_segments=len(Z),
                catchment_initiation_range_km2=[float(initiation[~sea].min()),float(initiation[~sea].max())],regional_gate_km=gate,regional_gate_height_m=at_gate,
                native_channel_height_range_m=[float(Z.min()),float(Z.max())])


def terrain(p,marine,region,base,coast,step,bbox,h,w):
    loc=p-bbox[:2]
    hv=region[tuple(loc.T)];bg=base[tuple(loc.T)]
    A,B,za,zb,active,far,proof=river_tree(p,marine,hv,step,bg)
    mid=(A+B)*.5;tree=cKDTree(mid);v=B-A;v2=np.sum(v*v,axis=1);dz=zb-za
    rr,cc=np.indices((h,w));rr=(rr+.5)/h-.5;cc=(cc+.5)/w-.5
    z=np.empty((len(p),h,w))
    grade_lower=np.zeros_like(z)
    for k,q in enumerate(p):
        if marine[k]:
            z[k]=0.;continue
        y,x=(q[0]+rr)*step[0],(q[1]+cc)*step[1]
        ty,tx=loc[k,0]+rr,loc[k,1]+cc
        hill=ndimage.map_coordinates(region,[ty,tx],order=1)
        background=ndimage.map_coordinates(base,[ty,tx],order=1)
        shore=ndimage.map_coordinates(coast,[ty,tx],order=1)
        points=np.column_stack((y.ravel(),x.ravel()))
        near=tree.query(points)[0].max()
        ids=tree.query_ball_point(q*step,near+np.linalg.norm(step)*.55+3.8)
        if not len(ids):raise ValueError('No tributary segment for actual hill cell')
        resistance=np.clip(1.+.53*gradnoise(y,x,4.2,-.25,765,1.41)+.22*gradnoise(y,x,1.9,.75,531),.65,1.35).ravel()
        hillflat=hill.ravel();lowest=np.full(len(points),np.inf);reach=np.full(len(points),np.inf)
        for first in range(0,len(ids),64):
            ix=np.array(ids[first:first+64],int);sa=A[ix];dv=v[ix]
            d0=points[:,None,0]-sa[:,0];d1=points[:,None,1]-sa[:,1]
            t=np.clip((d0*dv[:,0]+d1*dv[:,1])/v2[ix],0,1)
            distance=np.hypot(d0-dv[:,0]*t,d1-dv[:,1]*t)
            inside=13.*distance+12.*np.log1p((distance/.72)**1.75)
            ordinary=1.15*distance+2.1*np.log1p((distance/.82)**1.55)
            relief=(hillflat[:,None]*88.*np.tanh(inside/88.)+(1.-hillflat[:,None])*ordinary)*resistance[:,None]
            developed=active[ix,2]+t*(far[ix,2]-active[ix,2])
            width=active[ix,3]+t*(far[ix,3]-active[ix,3])
            depth=active[ix,4]+t*(far[ix,4]-active[ix,4])
            # The bank attachment steepens away from a nascent hollow until another
            # hillside controls the ground. The incised core fades all the way to zero at initiation.
            bank=depth*(-np.expm1(-np.minimum(64.,(distance/width)**1.72)))
            head_limit=9.5*(1.-developed)*np.log1p((distance/.44)**2)
            total=za[ix]+t*dz[ix]+relief+hillflat[:,None]*(bank+head_limit)
            ii=np.argmin(total,axis=1);ii0=np.arange(len(points));values=total[ii0,ii];smaller=values<lowest
            # Two competing beds can have the same level at very different distances.
            # The exposed rock low-pass must use the geometric nearest valley independent of which bed wins.
            reach=np.minimum(reach,np.min(distance,axis=1));lowest[smaller]=values[smaller]
        dist=reach.reshape((h,w))
        relief=(.019+.15*hill)*rock(y,x)+(.75+1.8*hill)*gradnoise(y,x,.53,-.56,851)
        candidate=lowest.reshape((h,w))+eased(dist/.96)*relief
        # Uplands retain rounded positive and negative relief within R19.
        # A smooth ceiling only matters at remote interfluves.
        signed_offset=candidate-background
        excess=np.maximum(0.,signed_offset-66.)
        candidate-=hill*(excess-29.*np.tanh(excess/29.))
        floor=np.maximum(.003,(background-99.5)*hill-.3)
        coast_fade=eased(shore/2.2)
        z[k]=np.maximum(.006,np.maximum(floor,candidate*coast_fade))
        grade_lower[k]=np.maximum(.003,floor)
    return z,grade_lower,proof
