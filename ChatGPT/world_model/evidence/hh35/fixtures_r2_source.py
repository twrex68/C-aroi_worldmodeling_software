"""Check two physical scales, neighboring derivations and marine terminal grades before real carving."""
import numpy as np
from scipy.spatial import cKDTree
from world_model.evidence.wa33.common import dispatch,write
from form import collector,neighbors,raw_land,saddle_smoothing,drainage


def case(n):
    rows,cols=np.indices((n,n));coords=np.column_stack((rows.ravel(),cols.ravel()))
    sea=coords[:,0]==n-1;h,w=11,13;step=np.array([h*.049,w*.048])
    yy,xx=np.indices((h,w))
    y=(coords[:,0,None,None]+(yy+.5)/h-.5)*step[0]
    x=(coords[:,1,None,None]+(xx+.5)/w-.5)*step[1]
    y,x=np.broadcast_arrays(y,x)
    cb=(n-1-rows)*.7
    line=np.column_stack((np.arange(n),np.full(n,n//2)))
    curve,head,chain=collector(line,step,cb,[0,0])
    base=np.maximum(0.,(n-1-y/step[0])*.7)
    coast=base*2.
    share=np.clip(y/(n*step[0]),0,1)
    tree=cKDTree(curve)
    pot,low=raw_land(y,x,base,coast,share,curve,head,chain,tree)
    for ix in (3,16):
        zp,lp=raw_land(y[ix],x[ix],base[ix],coast[ix],share[ix],curve,head,chain,tree)
        np.testing.assert_array_equal(zp,pot[ix]);np.testing.assert_array_equal(lp,low[ix])
    pot[sea]=low[sea]=0.
    nb=neighbors(coords);ew=np.full(len(coords),48.)
    from incision import dissect
    z,records=dissect(pot,low,sea,nb,coords,49.,ew,pot+100.)
    direction,area,_=drainage(z,sea,nb,49.,ew,True)
    assert (direction[~sea]>0).all() and (z[sea]==0.).all() and (z>=low).all()
    assert np.isclose(area[sea].sum(),np.sum(~sea)*h*w*49*48,rtol=1e-10)
    return dict(native_span=n,fine_dry_samples=int(z[~sea].size),marine_outlet_area_m2=area[sea].sum(),
                interior_relief_m=float(np.ptp(z[~sea])),conditioning=records)

def main(args):
    write(args.out/'FIXTURES.json',dict(status='PASS',cases=[case(n) for n in (9,16)]))
if __name__=='__main__':dispatch(main)
