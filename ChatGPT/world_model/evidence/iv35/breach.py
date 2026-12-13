"""Trade priority-flood flats for shallow through-valleys with distributed banks and spill grades."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage
from topography import DIRECTIONS,fill_and_route

@njit
def trace_spills(source,dry,hy,hx):
    h,w=source.shape
    n=h*w
    flat=source.ravel()
    spill=flat.copy()
    parent=np.full(n,-1,np.int32)
    order=np.empty(n,np.int32)
    visit=(~dry).copy()
    heap=[(0.,0)];heap.pop()
    for i in range(1,h-1):
        for j in range(1,w-1):
            if dry[i,j]:continue
            for di,dj in DIRECTIONS:
                if dry[i+di,j+dj]:
                    heapq.heappush(heap,(0.,i*w+j));break
    count=0
    while heap:
        level,p=heapq.heappop(heap)
        order[count]=p;count+=1
        i,j=p//w,p%w
        for di,dj in DIRECTIONS:
            ii,jj=i+di,j+dj
            if not (0<=ii<h and 0<=jj<w) or visit[ii,jj]:continue
            visit[ii,jj]=True;q=ii*w+jj
            step=np.hypot(di*hy,dj*hx)
            spill[q]=max(flat[q],level+.00022*step)
            parent[q]=p
            heapq.heappush(heap,(np.float64(spill[q]),q))
    return spill,parent,order[:count]

@njit
def incision(source,spill,parent,order,hy,hx):
    h,w=source.shape;z=source.ravel()
    # Most of a natural hollow survives. The outlet may incise a low saddle
    # until it meets the old downstream slope or the local bedrock budget.
    target=z+.08*(spill-z)
    for j in range(len(order)-1,-1,-1):
        q=order[j];p=parent[q]
        if p<0 or z[p]<=0:continue
        dist=np.hypot((p//w-q//w)*hy,(p%w-q%w)*hx)
        # A stream can breach a coastal bluff even where its upstream valley
        # lies far below the bluff top. Short incised outlets occupy little shore.
        minbed=max(.012,z[p]*.025,z[p]-142.)
        target[p]=min(target[p],max(minbed,target[q]-.00072*dist))
    return np.maximum(0.,z-target).reshape(source.shape)

def graded(source,dry,hy,hx):
    spill,parents,order=trace_spills(source,dry,hy,hx)
    cuts=incision(source,spill,parents,order,hy,hx)
    del spill,parents,order
    # Spread a narrow saddle cut progressively into both valley walls. Smoothing
    # the excavation footprint avoids diagonal one-cell trenches in the DEM.
    cut=ndimage.gaussian_filter(ndimage.maximum_filter(cuts,footprint=ndimage.generate_binary_structure(2,1)),.85)
    for depth,radius in ((1.,2),(4.,4),(11.,7),(25.,11)):
        central=np.maximum(cuts-depth,0.)
        y,x=np.ogrid[-radius:radius+1,-radius:radius+1]
        disk=x*x+y*y<=radius*radius
        shoulders=ndimage.gaussian_filter(ndimage.maximum_filter(central,footprint=disk),max(1.,radius*.57))
        cut=np.maximum(cut,.84*shoulders)
    # The converged outlet invert is the lower control. Lateral filtering is
    # allowed to open a bank, but cannot lift this invert back above its basin.
    cut=np.maximum(cuts,cut)
    terrain=np.where(dry,np.maximum(.017,source-np.minimum(source*.975,cut)),0.).astype('float32')
    return fill_and_route(terrain,dry,hy,hx)
