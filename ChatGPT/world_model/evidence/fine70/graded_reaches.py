"""Rasterise a graded reach network and route on planetary distances."""
import numpy as np
from scipy import ndimage as nd
from world_model.production_research.channel_network import connected_surface
from world_model.production_research.valley_landscape import fabric

def channels(shape, start, finish, table, seed):
    h,w=shape
    bed=np.full(shape,np.nan)
    exits=np.full(shape,-1,np.int32)
    entry=np.full(shape,-1,np.int32)
    rng=np.random.default_rng(seed)
    paths=[]
    # Endpoint clearance keeps incident arcs in distinct sectors.
    for n,(a,b) in enumerate(zip(start,finish)):
        delta=b-a
        length=np.linalg.norm(delta)
        t=np.linspace(0,1,int(4*length)+1)
        side=np.array([-delta[1],delta[0]])/length
        bends=np.sin(np.pi*t)**2*(rng.uniform(-.095,.095)+
              .045*np.sin(2*np.pi*t+rng.uniform(0,2*np.pi))+
              .035*np.sin(5*np.pi*t+rng.uniform(0,2*np.pi))+.021*np.sin(9*np.pi*t+rng.uniform(0,2*np.pi)))
        xy=np.rint(a+t[:,None]*delta+length*bends[:,None]*side).astype(int)
        xy=xy[np.r_[True,np.any(np.diff(xy,axis=0)!=0,axis=1)]]
        assert np.max(abs(np.diff(xy,axis=0)))==1
        paths.append(xy)
    # A center can be bypassed when perpendicular arms meet in a D8 corner.
    # Reserve the downstream exit and its one-ring before routing incoming arms.
    from collections import deque
    steps=[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
    starts={tuple(p[0]):p for p in paths}
    for n,xy in enumerate(paths):
        b=xy[-1]
        after=starts.get(tuple(b))
        if after is not None:
            forbidden={(int(y)+i,int(x)+j) for y,x in after[1:10] for i,j in steps+[(0,0)]}
            if any(tuple(p) in forbidden for p in xy[-7:-1]):
                stop=len(xy)-2
                while tuple(xy[stop]) in forbidden or np.max(abs(xy[stop]-b))<4:
                    stop-=1
                goal=tuple(xy[stop])
                back={tuple(b):None}
                queue=deque(back)
                while goal not in back:
                    y,x=queue.popleft()
                    for i,j in steps:
                        v=(y+i,x+j)
                        if v in forbidden or v in back:continue
                        back[v]=(y,x)
                        queue.append(v)
                suffix=[]
                while goal is not None:
                    suffix.append(goal)
                    goal=back[goal]
                xy=np.vstack((xy[:stop],suffix))
        s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(xy,axis=0),axis=1))]
        lo,hi=table['source_m'][n],table['receiver_m'][n]
        grade=lo+(hi-lo)*s/s[-1]
        grade[-1]=hi
        mask=((xy>=0)&(xy<shape)).all(axis=1)
        # A bend can leave the domain and return before its coarse endpoint.
        # Only the interval connected to the interior anchor belongs to this solve.
        outside=np.flatnonzero(~mask)
        if len(outside):
            if mask[0] and not mask[-1]:
                mask[outside[0]:]=False
            elif mask[-1] and not mask[0]:
                mask[:outside[-1]+1]=False
            else:
                raise ValueError("Unbound reach across exterior")
        if np.any(np.diff(np.flatnonzero(mask))!=1):
            raise ValueError("Disconnected edge segment")
        y,x=xy[mask].T
        assert len(y) and np.all(np.diff(grade)<0)
        if not mask[-1]:
            assert exits[y[-1],x[-1]]<0 and grade[mask][-1]>hi
            exits[y[-1],x[-1]]=n
        if not mask[0]:
            entry[y[0],x[0]]=n
        np.fmin.at(bed,(y,x),grade[mask])
    return bed,exits,entry

def build(guide,bed,seed):
    fixed=np.isfinite(bed)
    rng=np.random.default_rng(seed)
    # Interpolate residuals at several supports to continue grades through hillsides.
    h=guide.copy()
    for scale in (15.,6.,2.5):
        weight=nd.gaussian_filter(fixed.astype(float),scale)
        h+=nd.gaussian_filter(np.where(fixed,bed-h,0.),scale)/np.maximum(weight,.01)
    d=nd.distance_transform_edt(~fixed)
    noise=fabric(guide.shape,50.,rng,[(1150.,1.),(440.,.65),(165.,.26),(60.,.09)])
    span=nd.maximum_filter(guide,45)-nd.minimum_filter(guide,45)
    # Raise coherent interfluves above the routed drainage surface.
    relief=np.clip(.32*span,5.,12.)
    h+=np.tanh(d/6)*relief*(1.7+.95*np.tanh(noise)+.26*noise)
    h[fixed]=bed[fixed]
    bank=nd.maximum_filter(np.where(fixed,bed,-np.inf),3)
    h[~fixed]=np.maximum(h[~fixed],bank[~fixed]+.001)
    return connected_surface(h,np.ones_like(fixed),fixed,np.full_like(h,.001))

def receivers(z,transform,distance,y,x,exits):
    h,w=z.shape
    out=np.arange(z.size,dtype=np.int32).reshape(z.shape)
    for a in range(0,h,128):
        b=min(a+128,h)
        lat,lon=transform.latlon(y[a:b],x)
        best=np.zeros_like(z[a:b])
        base=out[a:b].copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                if not dy and not dx:continue
                rows=np.arange(a,b)+dy
                cols=np.arange(w)+dx
                valid=((rows>=0)&(rows<h))[:,None]&((cols>=0)&(cols<w))
                rows=np.clip(rows,0,h-1)
                cols=np.clip(cols,0,w-1)
                lt,ln=transform.latlon(y[rows],x[:,cols])
                run=distance(lat,lon,lt,ln)
                rate=(z[a:b]-z[rows[:,None],cols])/np.where(valid,run,1.)
                take=valid&(rate>best)
                best[take]=rate[take]
                out[a:b][take]=base[take]+dy*w+dx
    opened=exits>=0
    out[opened]=np.flatnonzero(opened)
    return out.ravel()
