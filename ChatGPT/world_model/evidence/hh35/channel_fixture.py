"""Exercise the curved-valley construction on two independently resolved 50 m coastal catchments."""
import numpy as np
from world_model.evidence.wa33.common import dispatch,write
from form import drainage,neighbors
from realism import raw_grade
from hill_streams import terrain

def run(n):
    yy,xx=np.indices((n,n));p=np.column_stack((yy.ravel(),xx.ravel()))
    sea=p[:,0]==n-1;region=np.clip((n-1-yy-1.)/max(1.,n*.33),0,1)
    base=35.+(n-1-yy)*2.5;dist=(n-1-yy)*2.2;h,w=45,27
    z,lower,records=terrain(p,sea,region,base,dist,np.array([2.20,1.3]),np.array([0,0,n,n]),h,w)
    adj=neighbors(p);ns=2200/h;ew=np.full(len(p),1300/w)
    z=raw_grade(z,lower,sea,adj,ns,ew);code,area,_=drainage(z,sea,adj,ns,ew,True)
    assert np.all(code[~sea]>0) and np.all(z[sea]==0.) and np.isfinite(z).all()
    assert records['channels']>0 and records['river_curve_segments']>records['channels']
    assert records['catchment_initiation_range_km2'][0]<records['catchment_initiation_range_km2'][1]
    assert np.isclose(area[sea].sum(),(~sea).sum()*ns*ew[0]*h*w,rtol=1.e-10)
    return dict(native_width=n,all_dry_samples=int(z[~sea].size),route=records)

def main(args):
    write(args.out/'FIXTURES.json',dict(status='PASS',cases=[run(8),run(13)]))
if __name__=='__main__':dispatch(main)
