"""Bounded incision through demonstrated spill sills on the revised 16/25 surface."""
import hashlib
import os
import sys
import tempfile
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.evidence.wa33.common import POLICY,dispatch,write
from world_model.safe_io import file_identity,load_json
from world_model.lp_production_store import publish
from world_model.obligations import declared
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hm33'))
from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ht35.routing import fill,direction
from world_model.evidence.ph37.repair import incision,fixtures
from world_model.evidence.lm37.mountain_relief_v1 import revise_original
from world_model.evidence.ph37.lone import LoneShape
from world_model.evidence.lh37.ordinary_shore import refine

def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    checks=fixtures();write(args.out/'FIXTURES.json',dict(status='PASS',checks=checks))
    policy=load_json(POLICY);store=Path(policy['destination'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    previous=load_json(HERE/'finish_r2/out/FINISHED.json')
    assert file_identity(store/previous['restart'])==previous['identity']
    with np.load(store/previous['restart']) as f:data={k:f[k] for k in f.files}
    p=data['coords'];old=data['height'];wet=data['wet'];codes=data['codes'];h,w=map(int,data['subdivision'])
    with np.load(store/plan['geography']) as f:geo={k:f[k] for k in f.files}
    box=geo['bbox'];local=tuple((p-box[:2]).T)
    raw=np.empty_like(old)
    for record in map(load_json,HERE.glob('build_r*/out/BUILT.json')):
        with np.load(store/record['restart']) as f:raw[f['index']]=f['height']
    seat=plan['seat'];step=geo['step']
    shape=LoneShape(tuple(np.array(seat['native_core_yx'])*step),tuple(seat['axes_km']),seat['bearing_rad'],
                    seat['effective_core_target_m'],seat['effective_tier_cap_m'],16250106)
    rr,cc=np.indices((h,w),dtype=float);rr=(rr+.5)/h-.5;cc=(cc+.5)/w-.5
    lower=np.empty_like(raw)
    for k,q in enumerate(p):
        at=q-box[:2]
        mean=ndimage.map_coordinates(geo['ordinary'],[at[0]+rr,at[1]+cc],order=1)
        if not geo['marine'][tuple(at)] and geo['distance_to_core_ink'][tuple(at)]>=-3.5:
            clearance=ndimage.map_coordinates(geo['distance_to_core_ink'],[at[0]+rr,at[1]+cc],order=1)
            raw[k]=revise_original(shape,(q[0]+rr)*step[0],(q[1]+cc)*step[1],raw[k],clearance)
        lower[k]=np.minimum(raw[k],np.maximum.reduce([np.full((h,w),.01),raw[k]-80.,mean-99.8]))
    got_wet,shore=refine(root,raw,p,geo['marine'][local],step,seed=16250106)
    np.testing.assert_array_equal(got_wet,wet)
    lower[wet]=0.
    core=tuple(previous['summit_index']);lower[core]=seat['effective_core_target_m'];raw[core]=lower[core]
    valid=np.ones(raw.shape,bool);nb=neighbors(p)
    lat,lon,south,east=data['transform'];R=10512070.
    ns=R*np.radians(-south/h);ew=R*np.radians(east/w)*np.cos(np.radians(lat+p[:,0]*south))
    cut=incision(raw,old,codes,valid,lower,nb,ns,ew,8.)
    final=fill(cut,valid,wet,nb,ns,ew);recv=direction(final,valid,wet,nb,ns,ew)
    assert np.isfinite(final).all() and np.all(final[~wet]>0.) and np.all(final[wet]==0.)
    assert np.all(recv[~wet]>0) and not recv[wet].any()
    assert final[core]==seat['effective_core_target_m']==final.max()
    assert np.count_nonzero(final==seat['effective_core_target_m'])==1
    assert np.all(cut>=lower) and (raw-cut).max()<=80.000001
    oldfill=old-raw;newfill=final-cut
    values=dict(old_fill_p90_p99_max_m=np.percentile(oldfill[~wet],[90,99,100]).tolist(),
        new_fill_p90_p99_max_m=np.percentile(newfill[~wet],[90,99,100]).tolist(),
        former_fill_over_10m=int((oldfill[~wet]>10.).sum()),new_fill_over_10m=int((newfill[~wet]>10.).sum()),
        cut_over_10m=int(((raw-cut)[~wet]>10.).sum()),cut_max_m=float((raw-cut).max()))
    key=hashlib.sha256(str([previous['identity'],file_identity(Path(__file__)),
        file_identity(HERE.parent/'ph37/repair.py')]).encode()).hexdigest()[:12]
    name=f'restart/lone-mountain/16-25-{key}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        temp=Path(folder);file=temp/'terrain.npz'
        np.savez_compressed(file,**dict(data,height=final,codes=recv))
        identity=file_identity(file)
        receipt=publish(store,'16-25-spill-candidate-'+key,{name:(file,identity)},
            dict(scope='Shape candidate, requires native visual inspection',previous=previous['identity'],**values),policy,temp)
    write(args.out/'CANDIDATE.json',dict(status='PHYSICAL_PASS_SHAPE_UNREVIEWED',key=key,restart=name,identity=identity,
         release=receipt,summit_index=list(core),**values))
if __name__=='__main__':dispatch(main)
