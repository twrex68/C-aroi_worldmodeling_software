import numpy as np
from .alluvium import migration, relief, constrain
from .floodplain import bend_frame


def test_relief():
    for n in (101,201):
        y,x=np.indices((n,n))
        t=(np.arange(n)-n//2)*50.
        path=np.column_stack([400*np.sin(t/1100),t])
        pts=np.column_stack([t*0+500,t])
        frame=bend_frame(path,50.)
        radius=np.full(n,120.)
        mem,sw=migration(path,frame,radius,pts,50.)
        mirrored=migration(path*[-1,1],bend_frame(path*[-1,1],50.),radius,pts*[-1,1],50.)
        np.testing.assert_allclose([mem,sw],mirrored)
        assert np.ptp(mem)>.1
        assert np.all(relief(2.,1.,100.,radius,3.,0.,mem,sw,1.)==2.)
        assert np.all(relief(2.,1.,5000.,radius,3.,0.,mem,sw,1.)==2.)
        base=abs(y-n//2)*.15+x*.001
        valid=(x>0)&(x<n-1)&(y>0)&(y<n-1)
        wet=(y==n//2)&valid
        edit=valid&~wet&(abs(y-n//2)<10)&(x>3)&(x<n-4)
        z=constrain(base,base+edit*np.sin(x/9),edit,valid,wet)
        np.testing.assert_array_equal(z[~edit],base[~edit])
        assert (np.diff(z[n//2:],axis=0)>0).all()
        assert (np.diff(z[:n//2+1],axis=0)<0).all()
        # A crop can be valid to the edge even when edits stop inside.
        full=np.ones_like(valid)
        padded=constrain(base,base+edit*np.sin(x/9),edit,full,y==n//2)
        np.testing.assert_array_equal(padded[~edit],base[~edit])
