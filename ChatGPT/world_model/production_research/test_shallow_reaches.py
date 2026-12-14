"""Check weak grades, small raster jogs and the fixed river margin."""
import numpy as np
from .shallow_reaches import mobility, refine
from .channel_network import forest


def test_reaches():
    # Neither a one-cell kink nor a minor incoming stream should hide
    # the alignment of the longer trunk.
    for pitch in (25.,50.,100.):
        t = np.arange(0., 8000., pitch)
        ids = np.arange(len(t))
        dest = np.minimum(ids+1, len(t)-1)
        pts = np.column_stack([t,pitch*(ids%7==0)])
        curved = np.column_stack([t,620.*np.sin(t/430.)])
        z = -t*.00001
        straight = mobility(pts,dest,ids+1,z,pitch)
        bent = mobility(curved,dest,ids+1,z,pitch)
        core = (t>=2000)&(t<=6000)
        assert np.median(straight[core])>.75
        assert np.median(bent[core])<np.median(straight[core])
        # Synthetic long open trough with a sub-centimetre drop per link.
        y,x = np.indices((int(7000/pitch)+1,int(5000/pitch)+1))
        wet = y==y.max()
        height = abs(x-x.shape[1]//2)*pitch*.03+(y.max()-y)*pitch*.00004
        inside = np.ones_like(wet)
        rec,_,_=forest(height,inside,wet)
        edit = (y>2)&(y<y.max()-3)&(x>2)&(x<x.max()-2)
        result,_,_ = refine(height,wet,rec.reshape(y.shape),np.s_[:,:],edit,pitch,29)
        assert np.array_equal(result[~edit],height[~edit])
        _,area,_=forest(result,inside,wet)
        assert area[wet.ravel()].sum()==height.size
        # Require the drainage itself to leave the inherited centre.
        main = (area.reshape(y.shape)*pitch**2>2.e6)&edit
        assert np.max(abs(x[main]-x.shape[1]//2))*pitch>=100.
