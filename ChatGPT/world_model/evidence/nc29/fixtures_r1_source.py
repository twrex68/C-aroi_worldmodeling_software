"""Exact analytical profiles, grid seams and mismatched water levels before production."""
import argparse
import json
import numpy as np
from pathlib import Path
from world_model.lp_fjord_terrain import carve_window,inverse,project

def main(out):
    v=np.array([[24.5,4.5,5,-100.,1.],[24.5,104.5,5,-97.5,1.],
                [24.5,44.5,4.,-99.,1.],[64.5,44.5,4.,-98.,1.]])
    q=np.array([0,2]);p=np.array([-1,0]);idx=np.arange(2)
    def get(a,b,s,stages):
        return carve_window(a,b,s,idx,q,idx,np.ones(2,bool),p,v,stages)
    observed=[]
    for size in (48,96):
        stages=np.zeros(2);bed,owners,other,_,_=get(0,0,size,stages)
        assert np.all(owners[24,5:min(96,size)]>=0)
        assert abs(bed[24,44]+99.)<1.e-5
        assert abs(bed[20,14]+49.875)<1.e-5
        assert abs(bed[21,14]+99.75)<1.e-5
        assert (other==-1).all()
        half=size//2
        parts=np.block([[get(r,c,half,stages)[0] for c in (0,half)] for r in (0,half)])
        np.testing.assert_array_equal(parts,bed)
        high=get(0,0,size,np.array([0.,853.44]))
        assert high[2][24,44]==1 and high[1][24,44]==0
        observed.append(dict(size=size,wet=int(np.isfinite(bed).sum()),one_bank_cell_below_stage=-float(bed[20,14])))
    lat=np.array([60.,70.,80.]);lon=np.array([18.,68.,116.])
    rr,cc,k=project(lat,lon);a,b=inverse(rr,cc)
    np.testing.assert_allclose([a,b],[lat,lon],rtol=0,atol=1.e-10)
    out.mkdir(exist_ok=True,parents=True)
    (out/'FIXTURES.json').write_text(json.dumps(dict(status='PASS',fixtures=observed,ground_pitch_m=(50/k).tolist()),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args();main(args.out)
