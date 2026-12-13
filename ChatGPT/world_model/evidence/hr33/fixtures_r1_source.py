"""Exercise two different signed interiors and the protected collar at the original 50 m pitch."""
import argparse
import json
from pathlib import Path
import numpy as np
from refine import valley_relief,HALO


def test(size):
    y,x=np.mgrid[:size,:size]
    a=size*.55+.12*size*np.sin(y/25)
    sharp=np.maximum(0.,abs(x-a)-10.)*.8+.064*y+52.+1.5*np.cos((x+2*y)/13.)
    domain=np.ones_like(sharp,bool)
    domain[:6]=False;domain[:,:8]=False;domain[-7:]=False;domain[:,-9:]=False
    z=valley_relief(sharp,domain,1123,4923,50.,49.)
    np.testing.assert_array_equal(z[~domain],sharp[~domain])
    assert (abs(z-sharp)>.1).any() and np.all(abs(z-sharp)<10.001)
    # Independent overlapping numerical processing must agree at the centre.
    cut=size//2
    left=valley_relief(sharp[:,:cut+HALO],domain[:,:cut+HALO],1123,4923,50.,49.)
    right=valley_relief(sharp[:,cut-HALO:],domain[:,cut-HALO:],1123,4923+cut-HALO,50.,49.)
    err=max(np.max(abs(z[:,:cut]-left[:,:cut])),np.max(abs(z[:,cut:]-right[:,HALO:])))
    assert err<.001,err
    return dict(size=size,interface_max_m=float(err),maximum_change_m=float(np.max(abs(z-sharp))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    records=[test(size) for size in (224,386)]
    (a.out/'TESTS.json').write_text(json.dumps(dict(status='PASS',cases=records),indent=2)+'\n',encoding='utf-8')
