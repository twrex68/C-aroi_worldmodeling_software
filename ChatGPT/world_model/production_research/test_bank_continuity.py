import numpy as np
from .bank_continuity import rebuild


def test_continuity():
    for n in (151,301):
        y,x = np.indices((n,n))
        axis = np.column_stack((np.full(n,n//2),np.arange(n)))
        d = abs(y-n//2)
        wet = d<=2
        z = np.where(wet,-3.,1.+.0005*d)
        levels = np.zeros(n)
        def run():
            return rebuild(z,wet,axis,x,levels,levels+100,levels+3,n//2,50.,133)
        result = run()
        assert np.array_equal(result,run())
        fixed = wet | (d>=70) | (x==0) | (x==n-1)
        assert np.array_equal(result[fixed],z[fixed])
        interior = (x>25)&(x<n-25)
        assert np.median(result[interior & (d==3)])>5
        sample = result[n//2+10:n//2+42,26:-26]
        assert np.std(sample)>1 and np.isfinite(result).all()
