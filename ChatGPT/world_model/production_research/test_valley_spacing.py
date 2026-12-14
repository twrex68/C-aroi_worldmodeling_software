"""Aligned slopes, isolated valleys and protected outlets."""
import numpy as np
from .valley_spacing import swath, _refine
from .channel_network import forest


def test_spacing():
    for pitch in (25.,50.,100.):
        y,x = np.indices((int(4800/pitch)+1,int(4100/pitch)+1))
        h = (y.max()-y)*pitch*.00025
        mid = x.shape[1]//2
        first = mid-round(170/pitch)
        last = mid+round(170/pitch)
        assert not swath(h,pitch).any()
        h[:,first] -= 2.
        assert not swath(h,pitch).any()
        h[:,last] -= 2.
        assert swath(h,pitch)[len(y)//2,first]>.75
        assert swath(h.T,pitch)[last,len(y)//2]>.75
        diagonal = np.where((x==y)|(x-y==2*max(2,round(185./pitch))),-2.,0.)
        assert swath(diagonal,pitch).max()>.75
        wet = y==y.max()
        inside = np.ones_like(wet)
        edit = (y>2)&(y<y.max()-3)&(x>2)&(x<x.max()-3)
        rec,_,_ = forest(h,inside,wet)
        result,_,_ = _refine(h,wet,rec.reshape(h.shape),np.s_[:,:],edit,pitch,60)
        assert np.array_equal(result[~edit],h[~edit])
        assert np.any(result[edit]!=h[edit])
        _,area,_=forest(result,inside,wet)
        assert area[wet.ravel()].sum()==h.size
