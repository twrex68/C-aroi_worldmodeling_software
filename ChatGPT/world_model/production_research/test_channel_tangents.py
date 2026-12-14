"""Short valley floors, opposite bank preferences and frozen margins."""
import numpy as np
from .channel_network import forest
from .channel_tangents import refine, tangents


def test_tangents():
    for pitch in (25.,50.,100.):
        y,x = np.indices((int(5500/pitch)+1,int(4200/pitch)+1))
        mid = x.shape[1]//2
        wet = y==y.max()
        inside = np.ones_like(wet)
        mask = (y>2)&(y<y.max()-3)&(x>2)&(x<x.max()-3)
        local = np.arange(y.size).reshape(y.shape)
        for side in (1,-1):
            height = (abs(x-mid)*.07+side*(x-mid)*.042)*pitch + (y.max()-y)*pitch*.00005
            rec,area,_ = forest(height,inside,wet)
            shifts = tangents(height,rec,area,local,mask,pitch,np.random.default_rng(31))
            first = np.flatnonzero(shifts[1,:,mid])[0]
            assert shifts[1,first,mid]*side<0
            result,_,_=refine(height,wet,rec.reshape(y.shape),np.s_[:,:],mask,pitch,31)
            assert np.array_equal(result[~mask],height[~mask])
            _,new_area,_=forest(result,inside,wet)
            assert new_area[wet.ravel()].sum()==y.size
            bed=(new_area.reshape(y.shape)*pitch**2>2.e6)&mask
            assert np.max(abs(x[bed]-mid))*pitch>=pitch
            assert np.ptp(result[wet])==np.ptp(height[wet])
