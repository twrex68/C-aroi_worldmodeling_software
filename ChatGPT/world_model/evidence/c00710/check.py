import numpy as np
from bedding import band,shelf_width
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch,write

def main(a):
    assert declared.record()['declaration']['no_world_region']
    q=np.arange(2000)/2000
    np.testing.assert_array_equal(band(q,0.),q)
    u=np.linspace(-.14,.14,2001)
    for width in (.02,.38,.68,.8):
        x=q[::37,None]+u
        k=np.floor(x)
        v=x-k
        ref=k+np.where(v<width,.18*v,.18*width+(v-width)*(1-.18*width)/(1-width))
        np.testing.assert_allclose(band(q[::37],width),np.average(ref,axis=1,weights=1-abs(u)/.14),atol=2e-7)
        y=band(q,width)
        assert np.min(np.diff(np.r_[y,1+y[0]]))>0
    w=shelf_width(np.exp(np.tile(np.linspace(-1,1,160),(90,1))))
    assert w.min()==0 and w.max()==.8 and np.all(np.diff(w,axis=1)>=-1e-14)
    write(a.out/'CHECKS.json',dict(pinch_out_exact=True,convolution_matches=True,strictly_increasing=True,graded_material_width=True))
if __name__=='__main__':dispatch(main)
