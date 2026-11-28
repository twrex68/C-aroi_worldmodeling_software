"""Check fixed submerged grades, wet-only connectivity and descending repairs on two panel sizes."""
import argparse
import json
from pathlib import Path
import numpy as np
from build import drain_water
from check import trace

def run(out):
    records=[]
    for n in (17,41):
        y,x=np.indices((n,n))
        salt=x==0;wet=np.ones_like(salt);wet[3:n-3,n//2]=False
        z=x.astype(float);z[3:7,4:8]=4.
        fixed=(y==0)|salt
        repaired,change=drain_water(z,wet,salt,fixed)
        assert np.array_equal(z[fixed],repaired[fixed]) and change['maximum_m']<1e-6 and change['changed']>0
        assert not trace(repaired,wet,salt,50,50)[2].any()
        records.append(dict(size=n,**change))
    only_diagonal=np.eye(5,dtype=bool)
    try:
        drain_water(np.ones((5,5)),only_diagonal,only_diagonal&(np.indices((5,5))[0]==0),np.zeros((5,5),bool))
    except ValueError:
        pass
    else:
        raise AssertionError('A point contact must not connect open water through dry banks')
    out.mkdir(parents=True,exist_ok=True)
    (out/'FIXTURES.json').write_text(json.dumps(records,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();run(a.out)
