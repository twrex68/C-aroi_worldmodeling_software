"""Test signed flank adjustments on rotated and differently spaced drainage graphs."""
import numpy as np
from .valley_profiles import construct
from .reach_profiles import solve
from .channel_network import forest, connected_surface
from scipy.ndimage import gaussian_filter


def test_recovery():
    results=[]
    for pitch in (25.,50.,100.):
        y,x=np.indices((int(7300/pitch)+1,int(6650/pitch)+1))
        edge=(x==0)|(x==x.max())|(y==0)|(y==y.max())
        seeds=edge|(x==x.max()//2)
        inside=np.ones_like(edge)
        rng=np.random.default_rng(427)
        grain=gaussian_filter(rng.normal(size=x.shape),150/pitch)
        height=40.+(abs(x-x.max()//2)*.0012+y*.0003)*pitch+.5*grain/grain.std()
        z=connected_surface(height,inside,seeds,pitch*.001*np.exp(rng.normal(size=x.shape)*.45))
        for flip in (False,True):
            a,b,c=[np.ascontiguousarray(q.T if flip else q) for q in (z,inside,seeds)]
            mobile=~c
            mobile[5:10,2:-2]=False
            g,n,_=forest(a,b,c)
            start,proposal,_=construct(a,b,c,mobile,pitch,a)
            out,info=solve(a,start,proposal,b,c,mobile,pitch)
            control,base=solve(a,start,proposal,b,c,mobile,pitch,coupled=False)
            assert np.any(control!=out)
            assert info['stations']==base['stations'] and info['stations']>0
            info['control_mae']=base['final_mae']
            rr,nn,_=forest(out,b,c)
            assert np.array_equal(g,rr) and np.array_equal(n,nn)
            locked=~mobile|(n.reshape(a.shape)*pitch**2>=1.e6)
            assert np.array_equal(a[locked],out[locked]) and np.isfinite(out).all()
            assert np.any(out!=a) and np.any(proposal!=out)
            assert np.isfinite(proposal).all() and np.array_equal(proposal[locked],a[locked])
            results.append(dict(pitch=pitch,flip=flip,**info))
    return results


def test_exclusions():
    y,x=np.indices((50,60))
    z=10.+x*1.+y*.3
    edge=(x==0)|(x==x.max())|(y==0)|(y==y.max())
    inside=np.ones_like(edge)
    for editable in (inside,~inside):
        result,_=solve(z,z,z,inside,edge,editable,50.)
        assert np.array_equal(z,result)
        tampered=z.copy()
    tampered[0,0]+=1
    try:solve(z,z,tampered,inside,edge,inside,50.)
    except ValueError:pass
    else:raise AssertionError('Moved outlet')
    try:solve(z,z,z,inside,~inside,inside,50.)
    except ValueError:return
    raise AssertionError('Unbound panel')
