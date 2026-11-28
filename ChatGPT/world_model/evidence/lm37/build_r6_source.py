"""Generate bounded final-grid terrain sectors around the mapped 106 mountain."""
import hashlib
import os
import tempfile
from pathlib import Path

import numpy as np
from scipy import ndimage

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.ph37.exact_hills import exact_hill_evaluation
from world_model.evidence.ph37.lone import LoneShape, seated_lone
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
SECTORS=8


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    source=store/plan['geography']
    assert file_identity(source)==plan['geography_identity']
    pruner=EV/'lh37/curve_bounds.py'
    assert file_identity(pruner)['sha256']=='95ab9eb147f1fe02fba087dd0ad768139a45249ed43b6b69620f25fc784f378e'
    proof_file=HERE/'speed_r1/out/EXACT.json'
    proof=load_json(proof_file)
    assert proof['status']=='PASS' and proof['geometry']==plan['geography_identity']
    for name,identity in proof['code'].items():
        assert file_identity(EV/name)==identity
    with np.load(source) as file:
        data={name:file[name] for name in file.files}
    box=data['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    coords=np.argwhere(data['dry']|data['marine'])+box[:2]
    local=tuple((coords-box[:2]).T);marine=data['marine'][local]
    h,w=map(int,data['subdivision']);step=data['step']
    baseline=load_json(HERE/'build_r1/out/BUILT.json')
    key=hashlib.sha256(str([plan['geography_identity'],file_identity(HERE/'build_r1_source.py'),
        file_identity(EV/'ph37/lone.py'),file_identity(pruner)]).encode()).hexdigest()[:12]
    assert key==baseline['key'] and baseline['plan']==plan['geography_identity']
    done={r['sector'] for r in map(load_json,HERE.glob('build_r*/out/BUILT.json')) if r['key']==key}
    sector=next(i for i in range(SECTORS) if i not in done)
    bounds=np.linspace(0,len(coords),SECTORS+1).astype(int)
    indices=np.arange(bounds[sector],bounds[sector+1])
    empty=np.zeros_like(data['hill_weight'])
    with exact_hill_evaluation():
        terrain,lower,summary,network=fine_fields(coords,marine,data['hill_weight'],empty,empty,
            data['ordinary'],data['coast'],step,box,h,w,indices)
    seat=plan['seat']
    shape=LoneShape(center_yx_km=tuple(np.array(seat['native_core_yx'])*step),
        axes_km=tuple(seat['axes_km']),bearing_rad=seat['bearing_rad'],peak_m=seat['effective_core_target_m'],
        tier_cap_m=seat['effective_tier_cap_m'],seed=16250106)
    row,col=np.indices((h,w),dtype=float)
    row=(row+.5)/h-.5;col=(col+.5)/w-.5
    signed_distance=data['distance_to_core_ink']
    for index,target in zip(indices,terrain):
        if marine[index]:
            continue
        q=coords[index];at=q-box[:2]
        if signed_distance[tuple(at)]>=-3.5:
            clearance=ndimage.map_coordinates(signed_distance,[at[0]+row,at[1]+col],order=1)
            target[:]=seated_lone(shape,(q[0]+row)*step[0],(q[1]+col)*step[1],target,clearance)
    assert np.isfinite(terrain).all() and np.all(terrain[~marine[indices]]>0.)
    directory=f'restart/lone-mountain/16-25-{key}'
    name=f'{directory}/pregrade-{sector+1:02}.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder);file=tmp/'terrain.npz'
        np.savez_compressed(file,index=indices,coords=coords[indices],height=terrain)
        ident=file_identity(file);files={name:(file,ident)}
        curve_name=None
        if sector==0:
            curves=tmp/'curves.npz'
            np.savez_compressed(curves,start_yx_km=network[0],end_yx_km=network[1],
                start_bed_m=network[2],end_bed_m=network[3],
                start_area_age_development_width_depth=network[4],end_area_age_development_width_depth=network[5])
            curve_name=f'drainage/lone-mountain/16-25-{key}/curved-valley-controls.npz'
            files[curve_name]=(curves,file_identity(curves))
        receipt=publish(store,f'lone-mountain-16-25-{key}-part-{sector+1:02}',files,
            dict(plan=plan['geography_identity'],sector=sector,total=SECTORS,seat=seat,network=summary,
                 pruner_proof=file_identity(proof_file),source_code=file_identity(Path(__file__))),policy,tmp)
        assert all(file_identity(store/n)==i for n,(_,i) in files.items())
    write(args.out/'BUILT.json',dict(status='PASS',key=key,sector=sector,total=SECTORS,
        restart=name,identity=ident,release=receipt,plan=plan['geography_identity'],curved_supports=curve_name,
        first=int(indices[0]),end=int(indices[-1]+1),fine_samples=int(terrain.size),
        minimum_m=float(terrain.min()),maximum_m=float(terrain.max())))

if __name__=='__main__':dispatch(main)
