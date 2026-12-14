import numpy as np
from scipy.ndimage import distance_transform_edt
from numba import njit

@njit
def drainage(z):
    h,w=z.shape
    a=z.ravel()
    rec=np.arange(z.size)
    for y in range(1,h-1):
        for x in range(1,w-1):
            i=y*w+x
            best=0.
            for d in (-w-1,-w,-w+1,-1,1,w-1,w,w+1):
                slope=(a[i]-a[i+d])/(1. if abs(d)==1 or abs(d)==w else 1.41421356237)
                if slope>best:
                    best=slope
                    rec[i]=i+d
    return rec

@njit
def paths(z,rec,keep):
    area=np.ones(z.size)
    length=np.zeros_like(area)
    order=np.argsort(z.ravel())
    for i in order[::-1]:
        if i!=rec[i]:area[rec[i]]+=area[i]
    for i in order:
        if keep.flat[i] and rec[i]!=i:
            length[i]=length[rec[i]]+1
    return area,length

def survey(z,keep):
    rec=drainage(z)
    area,length=paths(z,rec,keep)
    report=[]
    for threshold in (0,1,5,10,30,60):
        i=int(np.argmax(length*(area>=threshold/.0025)))
        ids=[i]
        while length[ids[-1]]:ids.append(int(rec[ids[-1]]))
        j=ids[-1]
        report.append(dict(km2=threshold,start=list(map(int,divmod(i,z.shape[1]))),
             end=list(map(int,divmod(j,z.shape[1]))),cells=len(ids),outlet=area[j]*.0025,
             fall=z.flat[i]-z.flat[j],levels=np.percentile(z.ravel()[ids],[0,25,50,75,100]).tolist()))
    return report
