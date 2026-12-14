import numpy as np
from .rolling_divides import sculpt
from .channel_network import forest


def test_divides():
    for pitch in (25.,50.,100.):
        y,x=np.indices((171,203))
        wet=y==85
        z=abs(y-85)*.2+(203-x)*.001
        ok=np.ones_like(wet)
        rec,_,_=forest(z,ok,wet)
        groups=(x>140).astype(int)
        allowed=ok&(x>14)
        h,m,_=sculpt(z,wet,rec.reshape(z.shape),groups,np.s_[:,:],allowed,pitch,55)
        assert np.array_equal(h[~m],z[~m])
        assert not m[:,139:142].any() and not m[wet].any()
        assert np.std((h-z)[m])>1.
        _,area,_=forest(h,ok,wet)
        assert area[wet.ravel()].sum()==wet.size
