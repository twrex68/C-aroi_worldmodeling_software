"""Check the accelerated exact hill evaluator over two representative point clouds."""

import os
from pathlib import Path
from time import perf_counter

import numpy as np

from world_model.evidence.ht35.landform import contribution as existing
from world_model.evidence.ph37.efficient_field import contribution as tested
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def experiment(n,k,seed):
    rng=np.random.default_rng(seed)
    points=rng.uniform(-1.2,1.2,(n,2)); starts=rng.uniform(-5.,5.,(k,2))
    vectors=rng.uniform(-.13,.13,(k,2)); squared=np.sum(vectors**2,axis=1)
    bed=rng.uniform(80.,100.,k); dz=rng.uniform(-1.,1.,k)
    width=rng.uniform(.05,.95,k); dep=rng.uniform(1.,40.,k); head=rng.random(k)
    dwidth=rng.uniform(.05,.95,k)-width; ddep=rng.uniform(1.,40.,k)-dep; dhead=rng.random(k)-head
    hill=rng.random(n); rough=rng.random(n); ice=rng.random(n); res=rng.uniform(.70,1.32,n)
    for leaf in (hill,rough,ice):
        leaf[::10]=0.;leaf[2::10]=1.
    args=(points,np.arange(k),starts,vectors,squared,bed,dz,width,dep,head,dwidth,ddep,dhead,hill,rough,ice,res)
    initial=existing(*args); recovery=tested(*args)
    for a,b in zip(initial,recovery):
        np.testing.assert_array_equal(a,b)
    start=perf_counter(); existing(*args); middle=perf_counter();tested(*args);end=perf_counter()
    return dict(point_count=n,curve_segments=k,exact_height_and_distance=True,
                existing_seconds=middle-start, accelerated_seconds=end-middle)


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    write(args.out/'EFFICIENCY.json',dict(status='PASS',checks=[experiment(1215,350,133),experiment(4860,1400,135)]))


if __name__=='__main__':
    dispatch(main)
