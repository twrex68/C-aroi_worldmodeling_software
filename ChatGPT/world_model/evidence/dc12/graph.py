"""Strict read-only D8 graph. A tile edge is never a terminal by itself."""
import numpy as np
from numba import njit

D8=np.array([[-1,0],[1,0],[0,-1],[0,1],[-1,-1],[-1,1],[1,-1],[1,1]])
R=10512070.

@njit
def route(z,dry,dx,dy,links):
    # z is a sequence of rectangles with the same shape. links[k,dy+1,dx+1]
    # is the neighboring rectangle, or -1 for absent support.
    n,h,w=z.shape
    rec=np.full(z.size,-1,np.int32)
    for k in range(n):
        for y in range(h):
            ew=dx[k,y]
            lengths=(dy,dy,ew,ew,np.hypot(ew,dy))
            for x in range(w):
                if not dry[k,y,x]:
                    continue
                best=0.
                i=(k*h+y)*w+x
                for d in range(8):
                    v=y+D8[d,0]
                    u=x+D8[d,1]
                    other=links[k,1+v//h,1+u//w]
                    if other<0:
                        continue
                    v%=h
                    u%=w
                    slope=(z[k,y,x]-z[other,v,u])/lengths[min(d,4)]
                    if slope>best:
                        best=slope
                        rec[i]=(other*h+v)*w+u
    return rec

@njit
def accumulate(rec,dry,outlet,cellarea,width):
    # Kahn order keeps all cross-tile dependencies. No edge flow counted twice.
    degree=np.zeros(rec.size,np.uint8)
    area=np.zeros(rec.size,np.float64)
    queue=np.empty(rec.size,np.int32)
    end=np.full(rec.size,-1,np.int32)
    for i,j in enumerate(rec):
        if dry[i]:
            area[i]=cellarea[i//width]
            if j>=0:
                degree[j]+=1
        elif outlet[i]:
            end[i]=i
    tail=0
    for i in range(rec.size):
        if dry[i] and degree[i]==0:
            queue[tail]=i
            tail+=1
    head=0
    while head<tail:
        i=queue[head]
        head+=1
        j=rec[i]
        if j>=0:
            area[j]+=area[i]
            degree[j]-=1
            if dry[j] and degree[j]==0:
                queue[tail]=j
                tail+=1
    for k in range(tail-1,-1,-1):
        i=queue[k]
        j=rec[i]
        if j>=0:
            end[i]=end[j]
    return area,end,tail


def edges(name,z,dry,wet,lat,dy,dlon,links=None,border=None):
    z=np.ascontiguousarray(z,dtype=np.float64)
    dry=np.ascontiguousarray(dry,bool)
    wet=np.ascontiguousarray(wet,bool)
    assert not np.any(dry&wet) and np.array_equal(np.isfinite(z),dry|wet)
    if z.ndim==2:
        z,dry,wet=z[None],dry[None],wet[None]
    n,h,w=z.shape
    if links is None:
        assert n==1
        links=np.full((1,3,3),-1,np.int32)
        links[0,1,1]=0
    dx=R*np.deg2rad(abs(dlon))*np.cos(np.deg2rad(lat.reshape(n,h)))
    assert dy>0 and np.all(dx>0) and z.size<2**31
    rec=route(z,dry,dx,float(dy),links)
    cellarea=dx.ravel()*dy/1e6
    land=dry.ravel()
    sea=wet.ravel()
    area,end,sorted_count=accumulate(rec,land,sea,cellarea,w)
    count=int(land.sum())
    assert sorted_count==count
    bad=np.flatnonzero(land&(end<0)).astype('i4')
    sinks=np.flatnonzero(land&(rec<0)).astype('i4')
    if border is None:
        border=np.zeros(z.shape,bool)
    else:
        border=border.reshape(z.shape)
    border[:,::512,:]=border[:,:,::512]=True
    border[:,511::512,:]=border[:,:,511::512]=True
    border[:,-1,:]=border[:,:,-1]=True
    idx=np.flatnonzero(border.ravel()&(land|sea)).astype('i4')
    expected=float(np.dot(dry.sum(axis=2).ravel(),cellarea))
    delivered=float(area[sea].sum())
    trapped=float(area[sinks].sum())
    assert np.isclose(delivered+trapped,expected,atol=1e-8,rtol=1e-10)
    record=dict(name=name,shape=list(z.shape),dry=count,drained=count-len(bad),
        failed=len(bad),sinks=len(sinks),edge_samples=len(idx),area_km2=expected,
        delivered_km2=delivered,trapped_km2=trapped,exits=int((area[sea]>0).sum()))
    depth=spill(z.ravel(),bad,h,w,links) if bad.size else np.empty(0)
    record.update(disconnected=int(np.isnan(depth).sum()),positive_fill=int((depth>0).sum()),
                  max_fill_m=float(np.nanmax(depth,initial=0)))
    return record,dict(spill_depth_m=depth,edge=idx,area=area[idx],receiver=rec[idx],terminal=end[idx],
        failed=bad,sinks=sinks),rec

def fixtures():
    z=np.array([[8000.0002,8000.0001,8000.0,7999.9]])
    wet=np.array([[False,False,False,True]])
    lat=np.zeros(1)
    pitch=np.rad2deg(50/R)
    a,b,r=edges('chain',z,~wet,wet,lat,50,pitch)
    assert a['drained']==3 and r.tolist()==[1,2,3,-1]
    np.testing.assert_allclose(b['area'],[.0025,.005,.0075,.0075])
    links=np.full((2,3,3),-1,np.int32)
    links[:,1,1]=[0,1]
    links[0,1,2]=1
    links[1,1,0]=0
    shape=(2,1,2)
    c,d,t=edges('split',z.reshape(shape),(~wet).reshape(shape),wet.reshape(shape),np.zeros(2),50,pitch,links)
    for k in b:np.testing.assert_array_equal(b[k],d[k])
    links[0,1,2]=-1
    c,d,t=edges('missing',z.reshape(shape),(~wet).reshape(shape),wet.reshape(shape),np.zeros(2),50,pitch,links)
    assert d['failed'].tolist()==[0,1] and d['sinks'].tolist()==[1]
    c,d,t=edges('flat',np.array([[3.,2.,2.,1.]]),~wet,wet,lat,50,pitch)
    assert d['failed'].tolist()==[0,1]
    assert d['spill_depth_m'].tolist()==[0.,0.]
    c,d,t=edges('pit',np.array([[3.,1.,2.,0.]]),~wet,wet,lat,50,pitch)
    assert d['failed'].tolist()==[0,1]

    assert d['spill_depth_m'].tolist()==[0.,1.]

import heapq

@njit
def spill(z,bad,h,w,links):
    # Strictly draining cells already have a route whose highest point is
    # the cell itself. Seed their frontier and flood only failed components.
    size=h*w
    pending=np.zeros(z.size,np.bool_)
    levels=np.full(z.size,np.nan)
    pending[bad]=True
    heap=[(0.,np.int64(-1))]
    heap.pop()
    for i in bad:
        k=i//size
        y=i//w%h
        x=i%w
        for d in range(8):
            v=y+D8[d,0]
            u=x+D8[d,1]
            other=links[k,1+v//h,1+u//w]
            if other<0:continue
            j=other*size+(v%h)*w+u%w
            if not pending[j] and np.isfinite(z[j]) and np.isnan(levels[j]):
                levels[j]=z[j]
                heapq.heappush(heap,(z[j],np.int64(j)))
    while heap:
        level,i=heapq.heappop(heap)
        k=i//size
        y=i//w%h
        x=i%w
        for d in range(8):
            v=y+D8[d,0]
            u=x+D8[d,1]
            other=links[k,1+v//h,1+u//w]
            if other<0:continue
            j=other*size+(v%h)*w+u%w
            if pending[j]:
                pending[j]=False
                levels[j]=max(level,z[j])
                heapq.heappush(heap,(levels[j],np.int64(j)))
    return levels[bad]-z[bad]


