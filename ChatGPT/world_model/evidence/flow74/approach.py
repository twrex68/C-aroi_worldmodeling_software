"""Inspect final D8 channel geometry before reserving an approach. No elevation edits."""
import numpy as np
from scipy import ndimage as nd

# C-069 bend law, enumerated before reservation checks.
def options(line,h,strata,flow):
    w=h.shape[1]
    pts=np.array(np.divmod(line,w),float)
    dist=np.r_[0.,np.cumsum(np.hypot(*np.diff(pts,axis=1)))]
    s=np.linspace(0,dist[-1],int(4*dist[-1])+1)
    base=np.array([np.interp(s,dist,c) for c in pts])
    tangent=nd.gaussian_filter1d(base,7,order=1,axis=1,mode='nearest')
    normal=tangent[::-1]*np.array([[-1.],[1.]])/np.maximum(.001,np.hypot(*tangent))
    def bank(sign,width):
        samples=base+sign*normal*width
        return nd.map_coordinates(h,samples,order=1)+3*nd.map_coordinates(strata,samples,order=1)
    asymmetry=sum(nd.gaussian_filter1d(bank(-1,d)-bank(1,d),2*d) for d in (2.,4.,7.))/3
    curvature=np.sum(normal*np.gradient(tangent,axis=1),axis=0)
    force=np.tanh(asymmetry/4-22*nd.gaussian_filter1d(curvature,6))
    mobility=1.+2.5*np.sqrt(flow/(flow+400.))
    taper=np.minimum(1.,np.minimum(s,s[-1]-s)/4.)
    for weight in (1.,.65,.4,.25):
        y,x=np.rint(base+normal*force*mobility*taper*weight).astype(int)
        if y.min()<0 or x.min()<0 or y.max()>=h.shape[0] or x.max()>=w:continue
        cells=y*w+x
        cells=cells[np.r_[True,np.diff(cells)!=0]]
        if len(np.unique(cells))!=len(cells):continue
        if np.max(abs(np.diff(np.array(np.divmod(cells,w)),axis=1)))!=1:continue
        # Thin oversampled corners to the same diagonal step taken by actual flow.
        chain=[]
        for cell in cells:
            if len(chain)>1:
                j=chain[-2]
                if max(abs(j//w-cell//w),abs(j%w-cell%w))==1:
                    chain.pop()
            chain.append(cell)
        if len(chain)>=3 and not np.array_equal(chain,line):yield np.asarray(chain)

def admissible(line,path,valid):
    if path is None or len(path)<3 or path[0]!=line[0] or path[-1]!=line[-1]:return False
    if np.array_equal(path,line) or path.min()<0 or path.max()>=valid.size:return False
    if not valid.flat[path].all():return False
    # A later cell touching an earlier one creates a possible downhill shortcut.
    h,w=valid.shape
    seen=set()
    previous=None
    for i in path:
        y,x=divmod(int(i),w)
        if i in seen:return False
        if previous is not None:
            v,u=divmod(int(previous),w)
            if max(abs(y-v),abs(x-u))!=1:return False
        for v in range(max(y-1,0),min(h,y+2)):
            for u in range(max(x-1,0),min(w,x+2)):
                j=v*w+u
                if j!=previous and j in seen:return False
        seen.add(i)
        previous=i
    return True

def propose(line,valid,terrain,strata,area_km2):
    # Match legacy mobility at nominal 50 m pitch. Area includes upstream support.
    if not np.isfinite(area_km2) or area_km2<0:raise ValueError('invalid contributing area')
    # Preserve progressively longer approach tangents. Geometry is provisional
    # until the entire path passes the original live reservation mask.
    for trim in range(0,min(4,(len(line)-3)//2)+1):
        core=line[trim:len(line)-trim]
        for moved in options(core,terrain,strata,area_km2/.0025):
            path=np.concatenate((line[:trim],moved,line[len(line)-trim:]))
            if admissible(line,path,valid):return path
    return None
