"""Join the 16/25 sectors, fit its ordinary shore and retain strictly draining native terrain."""
import hashlib
import os
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage

from cearoi_metric_v1 import RADIUS_KM
from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.lh37.ordinary_shore import refine
from world_model.evidence.lm37.mountain_relief_v1 import revise_original
from world_model.evidence.ph37.lone import LoneShape
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'hm33'))
from world_model.evidence.ht35 import routing


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    file=store/plan['geography'];assert file_identity(file)==plan['geography_identity']
    with np.load(file) as f:data={k:f[k] for k in f.files}
    box=data['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    coords=np.argwhere(data['dry']|data['marine'])+box[:2]
    local=tuple((coords-box[:2]).T);marine=data['marine'][local]
    h,w=map(int,data['subdivision'])
    baseline=load_json(HERE/'build_r1/out/BUILT.json')
    records=[s for s in map(load_json,HERE.glob('build_r*/out/BUILT.json')) if s['key']==baseline['key']]
    assert len(records)==len({r['sector'] for r in records})==8
    z=np.full((len(coords),h,w),np.nan)
    populated=np.zeros(len(coords),bool)
    for row in records:
        assert file_identity(store/row['restart'])==row['identity']
        manifest=load_json(store/row['release']['manifest'])
        assert file_identity(store/row['release']['manifest'])['sha256']==row['release']['sha256']
        assert manifest['files'][row['restart']]==row['identity']
        with np.load(store/row['restart']) as f:
            indices=f['index']
            assert not populated[indices].any()
            np.testing.assert_array_equal(coords[indices],f['coords'])
            z[indices]=f['height'];populated[indices]=True
    assert populated.all() and np.isfinite(z).all()
    seat=plan['seat'];step=data['step']
    shape=LoneShape(tuple(np.array(seat['native_core_yx'])*step),tuple(seat['axes_km']),
                    seat['bearing_rad'],seat['effective_core_target_m'],seat['effective_tier_cap_m'],16250106)
    rr,cc=np.indices((h,w),dtype=float);rr=(rr+.5)/h-.5;cc=(cc+.5)/w-.5
    modified=0
    for k,q in enumerate(coords):
        at=q-box[:2]
        if not marine[k] and data['distance_to_core_ink'][tuple(at)]>=-3.5:
            clearance=ndimage.map_coordinates(data['distance_to_core_ink'],[at[0]+rr,at[1]+cc],order=1)
            z[k]=revise_original(shape,(q[0]+rr)*step[0],(q[1]+cc)*step[1],z[k],clearance)
            modified+=h*w
    core=np.flatnonzero(np.all(coords==plan['seat']['native_core_yx'],axis=1)).item()
    peak_index=(core,h//2,w//2)
    target=float(plan['seat']['effective_core_target_m'])
    assert abs(float(z[peak_index])-target)<1.e-8
    z[peak_index]=target
    wet,shore=refine(root,z,coords,marine,data['step'],seed=16250106)
    valid=np.ones(z.shape,bool)
    near=neighbors(coords)
    latitude,_,south,east=map(float,data['transform'])
    ns=RADIUS_KM*1000*np.radians(-south/h)
    ew=RADIUS_KM*1000*np.radians(east/w)*np.cos(np.radians(latitude+coords[:,0]*south))
    final=routing.fill(z,valid,wet,near,ns,ew)
    assert np.isfinite(final).all() and np.all(final[~wet]>0.)
    assert abs(float(final[peak_index])-target)<1.e-8
    assert float(final.max())<=plan['seat']['effective_tier_cap_m'] and float(final.max())<=8424.
    codes=routing.direction(final,valid,wet,near,ns,ew)
    assert np.all(codes[~wet]>0) and np.all(codes[wet]==0)
    raised=final[~wet]-z[~wet]
    assert raised.min()>=0.
    key=hashlib.sha256(str([baseline['key'],file_identity(Path(__file__)),
        file_identity(HERE.parent/'lh37/ordinary_shore.py'),file_identity(HERE/'mountain_relief_v1.py')]).encode()).hexdigest()[:12]
    name=f'restart/lone-mountain/16-25-{key}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);packet=tmp/'terrain-and-drainage.npz'
        np.savez_compressed(packet,coords=coords,height=final,codes=codes,wet=wet,
            signed=data['signed'][local],source_stamp=data['source_stamp'][local],
            subdivision=[h,w],transform=data['transform'],step=data['step'])
        identity=file_identity(packet)
        receipt=publish(store,'lone-mountain-16-25-final-'+key,{name:(packet,identity)},
            dict(plan=plan['geography_identity'],sources=[r['release'] for r in records],seat=plan['seat'],
                 shore=shore,source_code=file_identity(Path(__file__)),
                 local_relief_code=file_identity(HERE/'mountain_relief_v1.py')),policy,tmp)
        assert file_identity(store/name)==identity
    write(args.out/'FINISHED.json',dict(status='PASS',registry=declared.record()['registry_sha256'],key=key,
        restart=name,identity=identity,release=receipt,plan=plan['geography_identity'],
        dry_fine=int((~wet).sum()),wet_fine=int(wet.sum()),all_cells_have_strict_steepest_descent=int((~wet).sum()),
        source_effective_peak_m=[plan['seat']['source_summit_m'],target],source_effective_tier_cap_m=plan['seat']['effective_tier_cap_m'],
        summit_index=list(peak_index),summit_native=coords[core].tolist(),shore=shore,
        all_fill_percentiles_m=np.percentile(raised,[50,90,99,100]).tolist(),fill_over_1m=int((raised>1.).sum()),
        geometry=file_identity(file),maximum_cell_m=max(float(ns),float(ew.max()))))

if __name__=='__main__':dispatch(main)
