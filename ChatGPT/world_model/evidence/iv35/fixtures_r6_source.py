"""Exercise two enclosed hollows draining through real spill lips on anisotropic terrain."""
import numpy as np
from scipy import ndimage
from repair import graded
from topography import fill_and_route
from world_model.evidence.wa33.common import dispatch,write

def main(args):
    results=[]
    for n in (130,205):
        y,x=np.indices((n,n+13));r=np.hypot(y-n*.5,(x-n*.5)*.82)
        dry=r<n*.43;d=np.maximum(0.,n*.43-r)
        z=np.where(dry,1.8*d-1.55*d*np.exp(-((y-n*.49)**2+(x-n*.59)**2)/(n*.125)**2),0.)
        z=np.maximum(z+np.where(dry,1.8*np.sin(x/4.1)*np.cos(y/7.1),0.),0.).astype('float32')
        old,_,_=fill_and_route(z,dry,49.,46.)
        new,rc,acc=graded(z,dry,49.,46.)
        assert np.all(rc[dry]>0) and np.all(new[dry]>0) and np.all(new[~dry]==0)
        np.testing.assert_allclose(acc[~dry].sum(),dry.sum()*49*46/1.e6,rtol=2e-5)
        prior=int(np.count_nonzero(old>z+.06));remaining=int(np.count_nonzero(new>z+.06))
        assert remaining<prior and np.max(old-new)>1,(prior,remaining)
        results.append(dict(size=n,previously_raised=prior,still_raised=remaining,largest_change_m=float((old-new).max())))
    write(args.out/'TESTS.json',dict(status='PASS',fixtures=results))
if __name__=='__main__':dispatch(main)
