import numpy as np
from scipy.spatial import cKDTree
from .river_sections import sections


def fixtures():
    for pitch in (25.,50.,100.):
        for mode in ('straight','bends','vertical'):
            a = np.arange(0.,12001.,pitch)
            line = np.column_stack([np.zeros_like(a) if mode=='straight' else
                                    pitch*np.round(600*np.sin(a/1050)/pitch), a])/pitch
            pts = np.indices((int(4000/pitch)+1,len(a))).reshape(2,-1).T
            pts[:,0] -= int(2000/pitch)
            if mode=='vertical':
                line,pts = line[:,::-1],pts[:,::-1]
            d,j = cKDTree(line).query(pts)
            d *= pitch
            stage = 20.-.0001*a
            wet = d<150.
            bed = stage[j]+np.where(wet,-3*(1-.78*(d/150.)**2),14.+7*np.sin(a[j]/560))
            args = line,j,pts,bed,wet,stage,a*0+150.,a*0+3.,pitch,np.ones_like(d)
            z,w,width = sections(*args)
            assert np.array_equal(z,sections(*args)[0])
            assert np.array_equal(z[d==0],bed[d==0]) and w[d==0].all()
            assert np.array_equal(z[d>500],bed[d>500])
            assert np.array_equal(z<stage[j],w)
            assert np.any(w!=wet) and np.ptp(width)>40
            ratio = (stage[j[w]]-z[w]).sum()/(stage[j[wet]]-bed[wet]).sum()
            assert abs(ratio-1)<.18
            yield dict(mode=mode,pitch_m=pitch,volume_ratio=float(ratio),
                       wet_change=int((w!=wet).sum()))


def test_sections():
    assert len(list(fixtures()))==9
