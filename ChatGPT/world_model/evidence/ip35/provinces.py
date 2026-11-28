"""Form the prescribed number of separate rock plateaus within the signed island."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage

@njit
def connected_core(mask,quality,start,count):
    h,w=mask.shape;core=np.zeros((h,w),np.bool_);queued=core.copy()
    queue=[(-np.float64(quality[start//w,start%w]),start)];queued[start//w,start%w]=True
    size=0
    while queue and size<count:
        _,p=heapq.heappop(queue);r,c=p//w,p%w;core[r,c]=True;size+=1
        for dy,dx in ((0,1),(1,0),(-1,0),(0,-1)):
            y,x=r+dy,c+dx
            if 0<=y<h and 0<=x<w and mask[y,x] and not queued[y,x]:
                queued[y,x]=True;heapq.heappush(queue,(-np.float64(quality[y,x]),y*w+x))
    if size!=count:raise ValueError('The connected rock block is too small for its assigned plateau area')
    return core

def plateau_blocks(score,dry,y,x,n,proportion,hy,hx):
    # Work in the distorted local bedrock coordinates of the signed island.
    # A centroidal subdivision avoids tiny residual provinces on a long island.
    step=7;small=dry[::step,::step];ys=y[::step,::step][small];xs=x[::step,::step][small]
    raw=score[::step,::step][small];scaled=(raw-raw.min())/max(.01,float(np.ptp(raw)))
    weight=.55+.45*scaled
    k=int(np.argmax(raw));points=[(ys[k],xs[k])]
    for _ in range(1,n):
        dist=np.minimum.reduce([(ys-a)**2+(xs-b)**2 for a,b in points])
        k=int(np.argmax(dist*(.15+.85*scaled)));points.append((ys[k],xs[k]))
    for _ in range(9):
        region=np.argmin(np.stack([(ys-a)**2+(xs-b)**2 for a,b in points]),axis=0)
        updated=[]
        for i in range(n):
            use=region==i
            a=np.average(ys[use],weights=weight[use]);b=np.average(xs[use],weights=weight[use])
            idx=int(np.argmin(np.where(use,(ys-a)**2+(xs-b)**2,np.inf)))
            updated.append((ys[idx],xs[idx]))
        points=updated
    best=np.full(dry.shape,np.inf,np.float32);province=np.full(dry.shape,-1,np.int8)
    for i,(a,b) in enumerate(points):
        distance=(y-a)**2+(x-b)**2
        use=dry&(distance<best);province[use]=i;best[use]=distance[use]
    targets=np.bincount(province[dry],minlength=n)*proportion
    sizes=targets.astype(int)
    residual=round(dry.sum()*proportion)-sizes.sum()
    for j in np.argsort(targets-sizes)[::-1][:residual]:sizes[j]+=1
    answer=np.zeros_like(dry);summits=[]
    for i,(a,b) in enumerate(points):
        reg=province==i
        edge=ndimage.distance_transform_edt(reg,sampling=(hy,hx))
        allowed=reg&(edge>2.5*max(hy,hx))
        radius=max(.3,np.sqrt(reg.sum()*hy*hx/np.pi)*.001)
        relief=(score-np.percentile(score[reg],5))/max(.01,np.ptp(score[reg]))
        merit=.42*relief+.40*np.minimum(1.,edge/(900.*radius))-.32*((y-a)**2+(x-b)**2)/(radius*radius)
        peak=int(np.argmax(np.where(allowed,merit,-np.inf)))
        fragment=connected_core(allowed,merit.astype(np.float32),peak,int(sizes[i]))
        answer|=fragment
        py,px=np.unravel_index(peak,dry.shape);summits.append((float(y[py,px]),float(x[py,px])))
    labels,components=ndimage.label(answer,np.ones((3,3)))
    assert components==n and int(answer.sum())==int(sizes.sum())
    return answer,summits
