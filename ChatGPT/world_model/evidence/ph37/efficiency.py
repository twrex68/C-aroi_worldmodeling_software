"""Check the accelerated exact hill evaluator over two representative point clouds."""

import os
from pathlib import Path
from time import perf_counter

import numpy as np

from world_model.evidence.ht35 import landform
from world_model.evidence.lh37 import curve_bounds
from world_model.evidence.ph37.carve import erode_shape, load_controls
from world_model.evidence.ph37.efficient_field import contribution as tested
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import load_json


existing=landform.contribution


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
    root=Path(os.environ['CEAROI_ROOT']); declared.require_inside('lp',[0,0,7572,8192],root=root)
    checks=[experiment(1215,350,133),experiment(4860,1400,135)]
    store=Path(load_json(POLICY)['destination']); fields,key=load_controls(store)
    box=fields['bbox']; declared.require_inside('lp',box.tolist(),root=root)
    dry=fields['dry']; end=fields['terminal']; step=fields['step_km']; bg=fields['background']
    rows=np.argwhere(dry|end); p=rows+box[:2]; sea=end[tuple(rows.T)]; h,w=map(int,fields['subdivision'])
    rr,cc=np.indices(dry.shape)+box[:2,None,None]; y,x=p[sea][0]
    coast=np.minimum(fields['coast_km'],np.hypot((rr-y)*step[0],(cc-x)*step[1]))
    anchor=float(fields['terminal_ground']); void=np.zeros(dry.shape,float)
    checks_at=[np.flatnonzero(fields[name][tuple(rows.T)] != 0) for name in ('signed','stamp','rough')]
    choose=np.unique(np.concatenate([ix[np.linspace(0,len(ix)-1,14).astype(int)] for ix in checks_at]+[np.flatnonzero(sea)]))
    def fine():
        z,low,_,net=landform.fine_fields(p,sea,fields['hill_share'],void,void,bg,coast,step,box,h,w,choose,chart_datum=anchor)
        z+=anchor
        erode_shape(z,p,choose,fields,net,anchor,(h,w))
        return z,low,net
    start=perf_counter(); original=fine(); mid=perf_counter()
    selected=curve_bounds._evaluate
    curve_bounds._evaluate=tested
    try:
        with curve_bounds.conservative_curve_bounds():
            changed=fine()
    finally:
        curve_bounds._evaluate=selected
    stop=perf_counter()
    for a,b in zip((*original[:2],*original[2]),(*changed[:2],*changed[2])):
        np.testing.assert_array_equal(a,b)
    write(args.out/'EFFICIENCY.json',dict(status='PASS',checks=checks,actual=dict(source_key=key,
          point_count=int(len(choose)*h*w),compare='heights, lower controls, all curved network arrays',
          original_seconds=mid-start,combined_seconds=stop-mid)))


if __name__=='__main__':
    dispatch(main)
