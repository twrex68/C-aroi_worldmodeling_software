"""Develop connected valley floors through island saddles without filling the surrounding hollow."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage
from topography import DIRECTIONS,noise

@njit
def receivers(source,dry,hy,hx,resistance):
    h,w=source.shape;n=h*w
    levels=np.full(n,np.inf);parent=np.full(n,-1,np.int32)
    pending=[(0.,0)];pending.pop()
    for i in range(1,h-1):
        for j in range(1,w-1):
            if dry[i,j]:continue
            for dy,dx in DIRECTIONS:
                if dry[i+dy,j+dx]:
                    p=i*w+j;levels[p]=0.;heapq.heappush(pending,(0.,p));break
    order=np.empty(n,np.int32);count=0
    z=source.ravel();active=dry.ravel();rock=resistance.ravel()
    while pending:
        height,p=heapq.heappop(pending)
        if height!=levels[p]:continue
        order[count]=p;count+=1
        i,j=p//w,p%w
        for dy,dx in DIRECTIONS:
            ii,jj=i+dy,j+dx
            if not (0<=ii<h and 0<=jj<w):continue
            q=ii*w+jj
            if not active[q]:continue
            step=np.hypot(dy*hy,dx*hx)
            cost=max(z[q],height+.00075*step*(rock[p]+rock[q])*.5)
            if cost<levels[q]:
                levels[q]=cost;parent[q]=p;heapq.heappush(pending,(cost,q))
    return order[:count],parent

@njit
def open_spill(z,order,parent,hy,hx):
    # Each downstream grade is limited by the available positive head. The
    # path can emerge at the sea without raising any upstream hollow to its lip.
    h,w=z.shape;t=z.ravel().copy()
    for i in range(len(order)-1,-1,-1):
        q=order[i];p=parent[q]
        if p<0 or t[p]==0.:continue
        ds=np.hypot((q//w-p//w)*hy,(q%w-p%w)*hx)
        drop=min(.0014*ds,.013*t[q])
        t[p]=min(t[p],np.nextafter(t[q],np.float32(0.)),t[q]-drop)
    return t.reshape(z.shape)

def mellow(cuts):
    spread=ndimage.gaussian_filter(ndimage.maximum_filter(cuts,footprint=ndimage.generate_binary_structure(2,1)),.93)
    for base,r in ((1.,2),(4.,5),(13.,9)):
        soil=np.maximum(cuts-base,0.)
        y,x=np.ogrid[-r:r+1,-r:r+1]
        wider=ndimage.maximum_filter(soil,footprint=x*x+y*y<=r*r)
        spread=np.maximum(spread,.85*ndimage.gaussian_filter(wider,max(1.,r*.60)))
    return spread

@njit
def physical_flow(z,dry,hy,hx):
    h,w=z.shape;codes=np.zeros((h,w),np.uint8);acc=np.zeros((h,w),np.float32)
    order=np.argsort(z.ravel())
    for k in range(len(order)-1,-1,-1):
        p=order[k];i,j=p//w,p%w
        if not dry[i,j]:continue
        gain=0.;dest=-1
        for d,(dy,dx) in enumerate(DIRECTIONS):
            slope=(z[i,j]-z[i+dy,j+dx])/np.hypot(dy*hy,dx*hx)
            if slope>gain:gain=slope;dest=d
        if dest<0:raise ValueError('The measured island stream stops before the sea')
        dy,dx=DIRECTIONS[dest];codes[i,j]=dest+1
        acc[i,j]+=hy*hx*1.e-6;acc[i+dy,j+dx]+=acc[i,j]
    return codes,acc

def graded(source,dry,hy,hx):
    # The dry shore can enter at the marine datum in manufactured fixtures.
    # A positive two-centimetre lip separates that dry input from 0 m water.
    source=np.where(dry,np.maximum(source,.02),0.).astype(np.float32)
    y,x=np.indices(source.shape,dtype=np.float32);y*=hy*.001;x*=hx*.001
    key=source.shape[0]+3*source.shape[1]
    resistance=np.exp(1.85*noise(y,x,2.16,.71,key)+1.31*noise(y,x,.82,-.25,key+1)+.43*noise(y,x,.33,.91,key+4))
    del x,y
    order,paths=receivers(source,dry,hy,hx,resistance)
    del resistance
    axial=open_spill(source,order,paths,hy,hx)
    cuts=source-axial
    # Natural bank slopes can be lowered slightly while rounding both sides
    # of a narrow slot. Regrade its invert after each bank adjustment.
    composite=np.where(dry,np.minimum(axial,np.maximum(.012,source-mellow(cuts))),0.).astype(np.float32)
    graded_bed=open_spill(composite,order,paths,hy,hx)
    adjust=composite-graded_bed
    shoulder=ndimage.gaussian_filter(ndimage.maximum_filter(adjust,footprint=ndimage.generate_binary_structure(2,1)),.9)
    final=open_spill(np.where(dry,np.minimum(graded_bed,np.maximum(.012,composite-shoulder)),0.).astype(np.float32),order,paths,hy,hx)
    assert np.all(final[dry]>0.) and np.all(final<=source+.0001)
    code,flow=physical_flow(final,dry,hy,hx)
    return final,code,flow
