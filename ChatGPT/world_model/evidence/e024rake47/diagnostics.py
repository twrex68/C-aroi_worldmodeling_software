"""Image-independent comparison of straight links and local upland relief."""
import numpy as np
from scipy.ndimage import maximum_filter,minimum_filter,distance_transform_edt,convolve


def readout(d,wet,region,area,base,markers=None):
    y,x=d['origin']
    width=d['watershed'].shape[1]
    mobile=d['mobile']
    upland=distance_transform_edt(~wet)*50.>=3000
    def describe(dataset):
        z=dataset['ground']
        relief=maximum_filter(z,21)-minimum_filter(z,21)
        src,dst=dataset['donors'],dataset['receivers']
        delta=np.zeros(dataset['watershed'].size,np.int32)
        delta[src]=dst-src
        links=delta.reshape(dataset['watershed'].shape)[region]
        straight=np.zeros_like(mobile)
        parallel=np.zeros_like(mobile)
        long=np.zeros_like(mobile)
        for v,u in [(1,0),(0,1),(1,1),(1,-1)]:
            direct=abs(links)==abs(v*width+u)
            if v==0:kernel=np.ones((1,11),int)
            elif u==0:kernel=np.ones((11,1),int)
            else:kernel=np.eye(9,dtype=int)[::u]
            core=convolve(direct.astype('u1'),kernel,mode='constant')==kernel.sum()
            run=direct&(convolve(core.astype('u1'),kernel,mode='constant')>0)
            straight|=run
            size=15 if v*u else 21
            larger=np.eye(size,dtype=int)[::u] if v*u else np.ones((size if v else 1,size if u else 1),int)
            mid=convolve(direct.astype('u1'),larger,mode='constant')==size
            long|=direct&(convolve(mid.astype('u1'),larger,mode='constant')>0)
            # Look across the run, never wrapping at a window edge.
            padding=np.pad(run,14)
            for k in range(2,1+int(12/np.hypot(v,u))):
                for sign in (-1,1):
                    a=14+sign*k*u
                    b=14-sign*k*v
                    parallel|=run&padding[a:a+len(run),b:b+run.shape[1]]
        # Directional hollows are measured from raw ground without
        # requiring a mapped stream or a particular flow direction.
        grooves=np.zeros_like(mobile)
        for v,u in [(1,0),(0,1),(1,1),(1,-1)]:
            n=5 if v*u else 7
            kernel=np.eye(n,dtype=int)[::u] if v*u else np.ones((n if v else 1,n if u else 1),int)
            for k in (1,2):
                a=np.roll(z,(k*u,-k*v),(0,1))
                b=np.roll(z,(-k*u,k*v),(0,1))
                low=(np.minimum(a,b)-z)>.25
                low[:2]=low[-2:]=False
                low[:,:2]=low[:,-2:]=False
                core=convolve(low.astype('u1'),kernel,mode='constant')==n
                grooves|=low&(convolve(core.astype('u1'),kernel,mode='constant')>0)
        if markers is not None:
            markers.append(np.flatnonzero(mobile&straight&~long).tolist())
        result={}
        for label,mask in [('full',np.ones_like(mobile)),('editable',mobile),('fixed',~mobile)]:
            land=mask&upland
            result[label]=dict(short=int((mask&straight&~long).sum()),grooves=int((mask&grooves).sum()),links=int((mask&(links!=0)).sum()),
                 straight=int((mask&straight).sum()),parallel=int((mask&parallel).sum()),
                 upland_cells=int(land.sum()),low_relief=int((land&(relief<15)).sum()),
                 relief_m=float(np.median(relief[land])))
        return result
    return dict(prior=describe(base),final=describe(d))
