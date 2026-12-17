"""Independent short straight channel and bare-ground rake fixtures."""
import numpy as np
from .short_swales import runs, refine, ledges
from .channel_network import forest


def test_swales():
    for pitch in (25.,50.,100.):
        y,x = np.indices((int(6000/pitch)+1, int(4800/pitch)+1))
        cx = x.shape[1]//2
        plane = (y.max()-y)*pitch*.00006
        grooves = plane.copy()
        grooves[:,cx-6] -= 1.
        grooves[:,cx+6] -= 1.
        blank = np.zeros_like(x)
        assert not runs(plane,blank,x.shape[1],pitch)[1].any()
        detected = runs(grooves,blank,x.shape[1],pitch)[1]
        assert detected[2:-2,cx-6].all() and detected[2:-2,cx+6].all()
        assert not detected[:,cx].any()
        assert ledges(plane,pitch).max()<1.e-8
        terrace = plane+(x>=cx)*2.
        assert ledges(terrace,pitch)[y.max()//2,cx] > 1.
        wet = y==y.max()
        z = plane + .032*abs(x-cx)*pitch
        inside = np.ones_like(wet)
        rec,_,_=forest(z,inside,wet)
        edit=(y>2)&(y<y.max()-3)&(x>2)&(x<x.max()-2)
        result,_,_=refine(z,wet,rec.reshape(y.shape),np.s_[:,:],edit,pitch,51)
        assert np.array_equal(result[~edit],z[~edit])
        _,area,_=forest(result,inside,wet)
        assert area[wet.ravel()].sum()==z.size
        main=(area.reshape(z.shape)*pitch**2>2.e6)&edit
        assert np.any(x[main]!=cx)
