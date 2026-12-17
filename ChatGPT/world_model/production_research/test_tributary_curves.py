import numpy as np
from .tributary_curves import fair, refine, reconnect
from .channel_network import forest


def test_curves():
    # An inlet needs one restored step to reach an alternate exit.
    # Restoring every old receiver would reopen the abandoned groove.
    z = np.array([[5.,4.,3.,2.,1.]])
    rec = np.array([[1,2,3,4,4]])
    proposal = np.array([[5.,6.,2.5,6.,1.]])
    routed = np.array([[6.1,6.,2.5,6.,1.]])
    fixed = np.array([[True,False,False,False,True]])
    reconnect(proposal,routed,z,rec,np.argsort(z.ravel()),fixed & (routed>z),
              rec==np.arange(5),~fixed,np.ones_like(z))
    assert proposal.tolist()==[[5.,4.,2.5,6.,1.]]
    for pitch in (25., 50., 100.):
        x = np.arange(-24, 25)
        p = np.column_stack([np.minimum(x,0), np.maximum(x,0)])*pitch
        dest = np.minimum(x+25,48)
        q = fair(p,dest,x+25,np.full(49,600.),pitch,np.zeros_like(p))
        assert np.array_equal(q[[0,-1]], p[[0,-1]])
        assert np.linalg.norm(q[24]) > 45
        assert (q[24]-q[22]) @ (q[26]-q[24]) > 0
        y,x = np.indices((151,171))
        wet = y == 75
        h = abs(y-75)*.08 + abs(x-85)*.4
        rec,_,_ = forest(h,np.ones_like(wet),wet)
        mask = (abs(y-75)>5)&(x>10)&(x<160)&(y>2)&(y<148)
        a, count, _ = refine(h,wet,rec.reshape(h.shape),np.s_[:,:],mask,pitch,32)
        assert count and np.any(a!=h)
        assert np.array_equal(a[~mask],h[~mask])
        _, area, _ = forest(a,np.ones_like(wet),wet)
        assert area[wet.ravel()].sum()==wet.size
