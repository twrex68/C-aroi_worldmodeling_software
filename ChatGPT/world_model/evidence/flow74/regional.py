"""Accumulate physical area across the fine / regional interface without duplicating native sources."""
import numpy as np
from numba import njit

def areas(transform,radius_km,y_edges,x_edges):
    # Two spherical triangles per quadrilateral. Stream rows to bound memory.
    out=np.empty((len(y_edges)-1,len(x_edges)-1))
    def excess(a,b,c):
        dot=lambda u,v:np.sum(u*v,axis=-1)
        return 2*np.arctan2(abs(dot(a,np.cross(b,c))),1+dot(a,b)+dot(b,c)+dot(c,a))
    for start in range(0,len(out),128):
        lat,lon=transform.latlon(y_edges[start:start+129,None],x_edges[None,:])
        u,v=np.radians(lat),np.radians(lon)
        p=np.stack((np.cos(u)*np.cos(v),np.cos(u)*np.sin(v),np.sin(u)),axis=-1)
        a,b,c,d=p[:-1,:-1],p[:-1,1:],p[1:,1:],p[1:,:-1]
        out[start:start+128]=(excess(a,b,c)+excess(a,c,d))*radius_km**2
    if not np.isfinite(out).all() or np.any(out<=0):raise ValueError('invalid physical area')
    return out.ravel()

@njit
def _walk(q,mass,unknown):
    deg=np.zeros(len(q),np.int32)
    for i,j in enumerate(q):
        if i!=j:deg[j]+=1
    order=np.empty(len(q),np.int64)
    n=0
    for i in range(len(q)):
        if deg[i]==0:
            order[n]=i
            n+=1
    k=0
    while k<n:
        i=order[k]
        k+=1
        j=q[i]
        if j==i:continue
        mass[j]+=mass[i]
        unknown[j]|=unknown[i]
        deg[j]-=1
        if deg[j]==0:
            order[n]=j
            n+=1
    if n!=len(q):raise ValueError('regional cycle')
    return mass,unknown

def accumulate(q,weights,edge):
    if q.dtype.kind not in 'iu' or q.ndim!=1 or q.shape!=weights.shape or edge.shape!=q.shape:
        raise ValueError('misaligned graph')
    if q.min()<0 or q.max()>=len(q) or np.any(weights<0) or not np.isfinite(weights).all():
        raise ValueError('invalid graph input')
    mass,unknown=_walk(q,weights.astype(float),edge.astype(bool))
    if not np.isclose(mass[q==np.arange(len(q))].sum(),weights.sum(),rtol=1.e-10):
        raise ValueError('unbalanced outlet mass')
    return mass,unknown

def join(native,inside,centers,q,entry,exits,ports):
    n=q.size
    src=ports['source']
    dst=ports['receiver']
    incoming=np.flatnonzero(entry>=0)
    outgoing=np.flatnonzero(exits>=0)
    a=entry.flat[incoming]
    b=exits.flat[outgoing]
    ids=np.arange(len(native))
    if (entry.size!=n or exits.size!=n or q.min()<0 or q.max()>=n or
        not np.array_equal(np.flatnonzero(q==np.arange(n)),outgoing) or
        len(centers)!=inside.sum() or len(np.unique(centers))!=len(centers) or
        centers.min()<0 or centers.max()>=n or np.any(a>=len(src)) or np.any(b>=len(src)) or
        not np.array_equal(np.sort(src),ids[inside|inside[native]]) or
        not np.array_equal(native[src],dst) or
        not np.array_equal(np.sort(src[a]),ids[~inside&inside[native]]) or
        not np.array_equal(np.sort(src[b]),ids[inside&~inside[native]])):
        raise ValueError('interface mismatch')
    world=np.r_[q,n+native].astype(np.int64)
    world[n+src[a]]=incoming
    world[outgoing]=n+dst[b]
    world[n+ids[inside]]=centers
    return world

def regional(world,inside,coarse,fine,edge):
    return accumulate(world,np.r_[fine,np.where(inside,0.,coarse)],
                      np.r_[np.zeros(fine.size,bool),edge])

def uncertain_sources(z,domain):
    # Archived outer rows terminate. Flag every adjacent downhill recipient
    # of a potentially missing perimeter flow as well as the edge itself.
    from scipy import ndimage as nd
    rim=domain&~nd.binary_erosion(domain,np.ones((3,3),bool))
    potential=nd.maximum_filter(np.where(rim,z,-np.inf),3,mode='constant',cval=-np.inf)
    return (rim|(domain&(potential>z))).ravel()
