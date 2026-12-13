"""Establish raised LP-1 channel beds on a geographic graph before carving native valleys."""

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import Delaunay, cKDTree

from world_model.evidence.ht35.landform import eased, gradnoise, rock


def physical_network(coords, step, regional_floor, height_floor, outlets):
    """Fit downhill curves on the raised source structure and exact ordinary-ground receivers."""
    lo=coords.min(axis=0); shape=coords.max(axis=0)-lo+1
    mask=np.zeros(shape,bool);mask[tuple((coords-lo).T)]=True
    rng=np.random.default_rng(1319058)
    corners=np.array([[-.24,-.24],[-.24,.24],[.24,-.24],[.24,.24]])
    xy=(coords[:,None,:]+corners+rng.uniform(-.155,.155,(len(coords),4,2))).reshape(-1,2)
    pos=xy*step
    simp=Delaunay(pos).simplices
    pairs=np.unique(np.sort(np.concatenate([simp[:,[i,j]] for i,j in ((0,1),(1,2),(2,0))]),axis=1),axis=0)
    a,b=pairs.T; length=np.linalg.norm(pos[a]-pos[b],axis=1)
    keep=length<2.65
    for t in (.18,.36,.54,.72,.9):
        q=np.floor(xy[a]*(1.-t)+xy[b]*t+.5).astype(int)-lo
        keep &= mask[tuple(q.T)]
    a,b,length=a[keep],b[keep],length[keep]
    z=regional_floor(xy); valley=height_floor(xy)
    y,x=((pos[a]+pos[b])*.5).T
    resistance=np.exp(.79*gradnoise(y,x,7.7,.51,351)+.36*gradnoise(y,x,3.1,-.87,432))
    friction=length*resistance
    up_a=np.maximum(0.,valley[a]-valley[b]); up_b=np.maximum(0.,valley[b]-valley[a])
    rows=np.r_[a,b];cols=np.r_[b,a]
    # In the search away from water, exposing a lower upstream bed costs an adverse step.
    values=np.r_[friction+.065*up_a,friction+.065*up_b]
    n=len(pos); terminal=np.repeat(np.isfinite(outlets),4); seeds=np.flatnonzero(terminal)
    graph=csr_matrix((np.r_[values,np.full(len(seeds),1.e-9)],
                      (np.r_[rows,np.full(len(seeds),n)],np.r_[cols,seeds])),shape=(n+1,n+1))
    cost,parent=dijkstra(graph,directed=True,indices=n,return_predecessors=True)
    assert np.isfinite(cost).all()
    parent=parent[:n];parent[terminal]=-1
    order=np.argsort(cost[:n]); channel=valley.copy(); channel[terminal]=np.repeat(outlets[np.isfinite(outlets)],4)
    extent=np.full(n,np.prod(step)/4.); age=np.zeros(n)
    for i in order:
        j=parent[i]
        if j>=0:channel[i]=max(channel[i],channel[j]+.065*np.linalg.norm(pos[i]-pos[j]))
    for i in order[::-1]:
        j=parent[i]
        if j>=0:
            extent[j]+=extent[i]
            age[j]=max(age[j],age[i]+np.linalg.norm(pos[i]-pos[j]))
    active=extent>(2.4+.85*gradnoise(pos[:,0],pos[:,1],9.,.54,618));active[terminal]=True
    for i in order[::-1]:
        if active[i] and parent[i]>=0:active[parent[i]]=True
    upper=np.full(n,-1,int)
    for i in np.flatnonzero(active&~terminal):
        j=parent[i]
        if upper[j]<0 or extent[i]>extent[upper[j]]:upper[j]=i
    result=[]
    for i in np.flatnonzero(active&~terminal):
        j=parent[i]; v=pos[j]-pos[i];dist=np.linalg.norm(v);tangent=v/dist
        prev=tangent if upper[i]<0 else tangent+(pos[i]-pos[upper[i]])/np.linalg.norm(pos[i]-pos[upper[i]])
        onward=tangent if parent[j]<0 else tangent+(pos[parent[j]]-pos[j])/np.linalg.norm(pos[parent[j]]-pos[j])
        prev/=max(np.linalg.norm(prev),1.e-9);onward/=max(np.linalg.norm(onward),1.e-9)
        s=np.linspace(0.,1.,max(3,int(np.ceil(dist/.14))+1))
        t=s[:,None]
        curve=(2.*t**3-3.*t**2+1.)*pos[i]+(t**3-2.*t**2+t)*dist*prev+(-2.*t**3+3.*t**2)*pos[j]+(t**3-t**2)*dist*onward
        curve+=np.sin(np.pi*t)**2*.12*dist*np.sin(i*3.991)*tangent[::-1]*[1.,-1.]
        physical=channel[i]+s*(channel[j]-channel[i])
        width=(.028+.074*extent[i]**.31)*(.44+.56*eased(age[i]/4.))
        result.append((curve[:-1],curve[1:],physical[:-1],physical[1:],np.full(len(s)-1,width),np.full(len(s)-1,extent[i])))
    curves=tuple(np.concatenate([item[j] for item in result]) for j in range(6))
    assert np.all(curves[2]>curves[3])
    report=dict(irregular_supports=n,receiving_supports=int(terminal.sum()),segments=len(curves[0]),
                raised_guide_median_m=float(np.median(channel[~terminal])),
                forced_guide_lift_p50_p90_p99_m=np.percentile((channel-valley)[~terminal],[50,90,99]).tolist(),
                raised_reference_range_m=[float(z.min()),float(z.max())])
    return curves,report


class RaisedValleys:
    """Carve continuous fine terrain around distance- and catchment-scaled raised curves."""

    def __init__(self, curves):
        self.a,self.b,self.z0,self.z1,self.width,self.area=curves
        self.vector=self.b-self.a
        self.tree=cKDTree((self.a+self.b)*.5)

    def carve(self, y, x, surface, region):
        y,x=np.broadcast_arrays(y,x);points=np.column_stack((y.ravel(),x.ravel()))
        _,which=self.tree.query(points,k=min(16,len(self.a))); starts=self.a[which];v=self.vector[which]
        error=points[:,None,:]-starts
        t=np.clip(np.sum(v*error,axis=2)/np.sum(v*v,axis=2),0.,1.)
        distance=np.linalg.norm(error-t[:,:,None]*v,axis=2)
        on=self.z0[which]+t*(self.z1[which]-self.z0[which]);side=np.maximum(0.,distance-self.width[which])
        r=np.broadcast_to(region,y.shape).ravel()[:,None]
        strength=np.clip(r/1300.,0.,1.)
        high=155.*side**1.24+67.*side**1.74
        low=12.8*side+7.5*np.log1p((side/.8)**1.29)
        field=on+(high*strength+low*(1.-strength))
        bed=field.min(axis=1).reshape(y.shape)
        gap=distance.min(axis=1).reshape(y.shape)
        bed+=.17*rock(y,x)*eased((gap-.1)/.63)
        return np.minimum(surface,bed)
