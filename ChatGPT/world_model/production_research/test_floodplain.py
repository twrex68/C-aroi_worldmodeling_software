import numpy as np
from world_model.production_research.floodplain import bend_frame, banks


def test_banks():
    for n in (201, 401):
        y, x = np.mgrid[-n//2+1:n//2+1, -n//2+1:n//2+1]*50.
        axis = np.column_stack([np.zeros(n), x[0]])
        straight = bend_frame(axis, 50)
        np.testing.assert_allclose(straight[:, 2], 0.)
        axis[:, 0] = axis[:, 1]**2/9000
        frame = bend_frame(axis, 50)
        b = frame[n//2, 2]
        assert b > .3
        np.testing.assert_allclose(bend_frame(axis*[ -1, 1], 50)[:, 2], -frame[:, 2])
        def make(curve):
            return banks(7., 1., abs(y)-100., y, curve, 100., 0., 1.)
        z = make(b)
        np.testing.assert_allclose(z, make(-b)[::-1])
        np.testing.assert_allclose(make(0), make(0)[::-1])
        assert (z[abs(y)<100]==7).all() and (z[abs(y)>4000]==7).all()
        assert z[n//2-2, 0] > z[n//2+2, 0] > 1.
        assert np.isfinite(z).all()

def test_spread():
    from world_model.production_research.floodplain import spread_bend
    for n in (101, 201):
        y,x=np.indices((n,n)).reshape(2,-1)
        b=spread_bend(y,x,np.sign(x-n//2),50.).reshape(n,n)
        assert np.max(np.abs(np.diff(b,axis=1)))<.08
        np.testing.assert_allclose(b,-b[:,::-1],atol=1.e-12)
