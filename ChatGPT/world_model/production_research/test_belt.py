import numpy as np
from .belt import fit, landforms


def test_relief():
    for n in (81,141):
        y,x=np.indices((n,n))
        side=50.*(y-n//2)
        wet=abs(side)<100
        stage=4.+.002*x
        base=stage+np.maximum(abs(side)-50.,0.)*.005
        base[wet]=stage[wet]
        move=(abs(side)<1000)&~wet
        b=np.sin(2*np.pi*x/n)
        target=landforms(base,stage,abs(side)-100,100.,2.7,side,b,.3,1.)
        mirror=landforms(base,stage,abs(side)-100,100.,2.7,-side,-b,.3,1.)
        np.testing.assert_array_equal(mirror,target)
        assert (target[wet]==base[wet]).all()
        valid=np.ones_like(wet)
        fixed=fit(base,target,move,valid,wet)
        assert np.max(abs(fixed-base))>.1
        np.testing.assert_array_equal(base[~move],fixed[~move])
        def directions(z):
            a=z[1:-1,1:-1]
            return np.argmax([(a-z[1+i:n-1+i,1+j:n-1+j])/np.hypot(i,j)
                              for i in (-1,0,1) for j in (-1,0,1) if i or j],axis=0)
        dry=~wet[1:-1,1:-1]
        np.testing.assert_array_equal(directions(base)[dry],directions(fixed)[dry])
