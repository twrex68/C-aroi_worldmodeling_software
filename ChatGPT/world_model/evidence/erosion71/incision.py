"""Constrained path selection and fluvial incision for connected fine grids."""
import numpy as np
from scipy import ndimage as nd
from numba import njit
from heapq import heappop,heappush
from world_model.production_research.channel_network import connected_surface
from world_model.production_research.valley_landscape import fabric
from world_model.evidence.e024rake47.trace_network import count

def network(q, labels, entry, exits, centers):
    # Keep one full neighborhood around divides and the district interface.
    margin=nd.maximum_filter(labels,3)!=nd.minimum_filter(labels,3)
    m=labels.shape[1]//2
    margin[:,m-1:m+1]=True
    margin[[0,-1]]=True
    margin[:,[0,-1]]=True
    guard=nd.maximum_filter(margin,3)
    nodes=guard|(entry>=0)|(exits>=0)
    nodes.flat[centers]=True
    spine=nodes.ravel().copy()
    front=np.flatnonzero(spine)
    while front.size:
        following=q[front]
        front=following[~spine[following]]
        spine[front]=True
    upstream=np.bincount(q[spine],minlength=q.size)
    nodes.ravel()[spine&(upstream!=1)]=True
    return spine.reshape(labels.shape),nodes,guard

@njit
def least_cost(z,valid,a,b,top,bottom,left,right):
    # Reverse search. Charge uphill excursions and rock above the endpoint grade.
    w=z.shape[1]
    width=right-left
    cost=np.full((bottom-top,width),np.inf)
    trail=np.full((bottom-top,width),-1,np.int64)
    ya,xa=divmod(a,w);yb,xb=divmod(b,w)
    cost[yb-top,xb-left]=0.
    queue=[(0.,np.int64(b))]
    while queue:
        score,i=heappop(queue)
        y,x=divmod(i,w)
        if i==a:break
        if score>cost[y-top,x-left]:continue
        for v in range(max(top,y-1),min(bottom,y+2)):
            for u in range(max(left,x-1),min(right,x+2)):
                j=v*w+u
                if not valid[v,u] or i==j:continue
                da=np.hypot(v-ya,u-xa)
                db=np.hypot(v-yb,u-xb)
                level=(z.flat[a]*db+z.flat[b]*da)/(da+db)
                rise=z.flat[j]-level
                resist=.65+.55*np.tanh(rise/5.)+.08*max(rise,0.)
                val=score+np.hypot(v-y,u-x)*resist+.18*max(z.flat[i]-z.flat[j],0.)
                if val<cost[v-top,u-left]:
                    cost[v-top,u-left]=val
                    trail[v-top,u-left]=i
                    heappush(queue,(val,np.int64(j)))
    line=[np.int64(a)]
    if trail[ya-top,xa-left]<0:return line
    while line[-1]!=b:
        y,x=divmod(line[-1],w)
        line.append(trail[y-top,x-left])
    return line

def fair(route, valid, field, w):
    """Relax a path at subcell spacing in the erodibility field. Keep the endpoints."""
    points=np.array(np.divmod(route,w),float)
    dist=np.r_[0.,np.cumsum(np.hypot(*np.diff(points,axis=1)))]
    s=np.linspace(0,dist[-1],int(4*dist[-1])+1)
    base=np.array([np.interp(s,dist,c) for c in points])
    # Linearly extrapolate at the ends to avoid flat tangents.
    trend=points[:,0,None]+np.outer(points[:,-1]-points[:,0],s/s[-1])
    shape=nd.gaussian_filter1d(base-trend,13,axis=1,mode='nearest')
    path=trend+shape
    tangent=np.gradient(path,axis=1)
    normal=tangent[::-1]*np.array([[-1.],[1.]])/np.maximum(.001,np.hypot(*tangent))
    def probe(sign):
        return nd.map_coordinates(field,path+sign*normal*2,order=1,mode='nearest')
    side=2.8*np.tanh((probe(-1)-probe(1))/3)
    curve=shape+normal*nd.gaussian_filter1d(side,4)
    taper=np.minimum(1.,np.minimum(s,dist[-1]-s)/4)
    # Test the whole curve against other reaches before committing any of it.
    for weight in (1.,.65,.35):
        y,x=np.rint(trend+curve*taper*weight).astype(int)
        if y.min()<0 or x.min()<0 or y.max()>=field.shape[0] or x.max()>=w:continue
        if not valid[y,x].all():continue
        cells=y*w+x
        cells=cells[np.r_[True,np.diff(cells)!=0]]
        if len(np.unique(cells))!=len(cells):continue
        if np.max(abs(np.diff(np.array(np.divmod(cells,w)),axis=1)))!=1:continue
        return cells
    return None

def relocate(old,q,spine,nodes,terrain):
    h,w=old.shape
    bed=np.where(spine,old,np.nan)
    valid=np.zeros_like(spine)
    moved=attempted=0
    for first in np.flatnonzero(nodes):
        line=[first,int(q[first])]
        while not nodes.flat[line[-1]]:
            line.append(int(q[line[-1]]))
        if len(line)<15:continue
        attempted+=1
        line=np.array(line[2:-2])
        a,b=line[0],line[-1]
        y,x=np.divmod(line,w)
        top=max(1,y.min()-10);bottom=min(h-1,y.max()+11)
        left=max(1,x.min()-10);right=min(w-1,x.max()+11)
        if not (top<=y.min() and y.max()<bottom and left<=x.min() and x.max()<right):continue
        crop=np.s_[top:bottom,left:right]
        bed.flat[line]=np.nan
        valid[crop]=~nd.maximum_filter(np.isfinite(bed[top-1:bottom+1,left-1:right+1]),3)[1:-1,1:-1]
        valid.flat[[a,b]]=True
        alt=np.asarray(least_cost(terrain,valid,a,b,top,bottom,left,right))
        if len(alt)>=3:
            alt=fair(alt,valid,terrain,w)
        valid[crop]=False
        if alt is None or len(alt)<3 or np.array_equal(alt,line):
            bed.flat[line]=old.flat[line]
            continue
        # Smoothly apportion the available head according to local relief.
        pts=np.array(np.divmod(alt,w))
        run=np.hypot(*np.diff(pts,axis=1))
        fall=-np.diff(nd.gaussian_filter1d(terrain.flat[alt],2.))
        station=np.r_[0.,np.cumsum(run*(1+.55*np.tanh(fall)))]
        grade=old.flat[a]+(old.flat[b]-old.flat[a])*station/station[-1]
        grade[-1]=old.flat[b]
        assert np.all(np.diff(grade)<0)
        bed.flat[alt]=grade
        moved+=1
    return bed,dict(attempted=attempted,changed=moved)

@njit
def incision(height, links, strength, uplift, locked):
    # Implicit n=1 stream-power step. Process each receiver before its donors.
    z=height.ravel()
    updated=z.copy()
    for i in np.argsort(z):
        if locked[i]:continue
        k=strength[i]
        updated[i]=(z[i]+uplift[i]+k*updated[links[i]])/(1.+k)
    return updated.reshape(height.shape)

def condition(terrain,bed,resistance):
    fixed=np.isfinite(bed)
    lower=nd.maximum_filter(np.where(fixed,bed,-np.inf),3)
    h=np.where(fixed,bed,np.maximum(lower+.001,terrain))
    return connected_surface(h,np.ones_like(fixed),fixed,resistance)

def evolve(old,guide,q,labels,entry,exits,centers,route,seed):
    spine,nodes,guard=network(q,labels,entry,exits,centers)
    rng=np.random.default_rng(seed)
    regional=nd.gaussian_filter(guide,11)
    rock=fabric(old.shape,50.,rng,[(1300.,8.),(480.,5.),(165.,2.4),(65.,.8)])
    strata=fabric(old.shape,50.,rng,[(570.,.8),(175.,.45),(75.,.18)])
    potential=regional+rock+strata*2.5
    resistance=.14*np.exp(.6*np.clip(strata,-2,2))
    bed,report=relocate(old,q,spine,nodes,potential)
    fixed=np.isfinite(bed)
    # Continue the long wavelength component of the bed into the surrounding plain.
    base=regional.copy()
    for sigma in (14.,6.):
        support=nd.gaussian_filter(fixed.astype(float),sigma)
        base+=nd.gaussian_filter(np.where(fixed,bed-base,0.),sigma)/np.maximum(.01,support)
    surface=base+np.maximum(0.,19.+rock)
    # Solve diffusion at nested scales, with measured bed elevations as Dirichlet data.
    for scale in (10.,5.,2.5):
        weight=nd.gaussian_filter(fixed.astype(float),scale)
        residual=nd.gaussian_filter(np.where(fixed,bed-surface,0.),scale)
        surface+=residual/np.maximum(weight,.65/scale)
    d=nd.distance_transform_edt(~fixed)
    surface+=4.5*np.tanh(d/3.)
    surface+=np.minimum(1.,d/5)*fabric(old.shape,50.,rng,[(245.,2.2),(110.,1.1),(55.,.48)])
    blend=np.minimum(1.,nd.distance_transform_edt(~guard)/15.)
    surface=old+(surface-old)*blend
    h=condition(surface,bed,resistance)
    report.update(spine=int(spine.sum()),controls=int(nodes.sum()),guard=int(guard.sum()),iterations=[])
    previous=q
    for _ in range(4):
        links=route(h)
        dry=exits.ravel()<0
        if not np.all(h.ravel()[dry]>h.flat[links[dry]]):raise ValueError("Blocked outlet")
        area,n=count(links,np.ones(h.size,bool),~dry)
        assert n==h.size
        # Uplift relative to the held bed. The mobile slope steepens at its foot.
        length=np.hypot(*(np.array(np.divmod(links,h.shape[1]))-np.indices(h.shape).reshape(2,-1))).reshape(h.shape)
        k=5.*np.sqrt(area.reshape(h.shape)*.0025)/np.maximum(1.,length)
        k*=np.exp(-.35*np.clip(strata,-2.,2.))
        upstream=.95*blend
        incision_target=incision(h,links,k.ravel(),upstream.ravel(),fixed.ravel())
        cut=h-incision_target
        smooth=.28*(nd.gaussian_filter(h,1.25)-h)
        new=condition(incision_target+smooth,bed,resistance)
        report['iterations'].append(dict(changed_links=int((links!=previous).sum()),net_loss_m=float((h-new).mean()),max_cut_m=float(cut.max())))
        previous=links
        h=new
    return h,bed,report
