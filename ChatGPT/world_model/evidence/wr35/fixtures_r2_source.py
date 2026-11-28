"""Independent descending channel and overlapping relief fixtures at two sizes."""
import numpy as np
from form import MOVES, deposits, flood, routes
from world_model.evidence.wa33.common import dispatch,write


def trial(n):
    y,x=np.indices((n,n),dtype=float)
    q=np.abs(x-(n*.47+2*np.sin(y/16)))*.05-.13
    wet=q<0
    stage=1100.+.011*y
    z=stage+np.maximum(q,0)*22.
    z[n//2,n//4]-=10.
    z[0,0]=np.nan
    ew=np.linspace(49.,50.,n)
    w=flood(z,wet,50.,ew)
    d,inside=routes(w,wet,50.,ew)
    assert (w[np.isfinite(z)]>=z[np.isfinite(z)]).all() and np.array_equal(w[wet],z[wet])
    for yy,xx in zip(*np.where(inside&~wet)):
        a,b=yy,xx
        for _ in range(3*n):
            if wet[a,b]:break
            off=MOVES[d[a,b]];i,j=a+off[0],b+off[1]
            assert w[i,j]<w[a,b]
            a,b=i,j
        assert wet[a,b]
    assert inside.mean()>.85
    def sample(a,b,q):
        return deposits(a*.05+912.3,b*.05+323.2,q,.4,.65,10.6,190.)
    p=sample(y,x,q)
    np.testing.assert_array_equal(p[:,:n//2],sample(y[:,:n//2],x[:,:n//2],q[:,:n//2]))
    for boundary in (0.,.4,.65,10.6):
        assert not np.any(sample(y,x,np.full_like(q,boundary)))
    assert np.all(p>=0.)
    return dict(size=n,drained=int(inside.sum()),raw_pit_repair_m=float(np.nanmax(w-z)))


def main(args):write(args.out/'TESTS.json',dict(status='PASS',fixtures=[trial(n) for n in (129,257)]))

if __name__=='__main__':dispatch(main)
