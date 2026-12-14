import numpy as np
from .valley_landscape import landscape,dissect,drain


def test_relief():
    for n in (151,301):
        y,x=np.indices((n,n))
        axis=np.column_stack([np.full(n,n//2),np.arange(n)])
        stage=np.linspace(30,25,n)
        wet=abs(y-n//2)<2
        valid=np.ones_like(wet)
        z,wall=landscape(axis,np.full(n,90.),stage,np.full(n,3.),x,
                         np.sin(y/18.),50.,71)
        assert np.ptp(z)>10
        g=dissect(z,stage[x],wet,valid,wall,50.,3)
        assert np.isfinite(g).all()
        np.testing.assert_array_equal(g[wet],stage[x][wet])
        assert np.any(g[~wet]<z[~wet])
        fixed=drain(np.pad(g,1),np.pad(valid,1),np.pad(wet,1))
        low=np.minimum.reduce([fixed[1+i:1+i+n,1+j:1+j+n]
                               for i in (-1,0,1) for j in (-1,0,1) if i or j])
        assert np.all(low[~wet]<fixed[1:-1,1:-1][~wet])
        from .valley_landscape import contact_grade,boundary_grade
        boundary_grade(g,valid,wet)
        joined=contact_grade(np.pad(g,1),np.pad(valid,1),np.pad(wet,1),1+n//2)
        np.testing.assert_array_equal(joined[1:-1,1:-1][wet],stage[x][wet])
        np.testing.assert_array_equal(joined[1:-1,n//2][~wet[:,0]],joined[1:-1,n//2+1][~wet[:,0]])
