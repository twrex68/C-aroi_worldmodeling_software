"""Recover the actual curved tributary guides and their absolute bed grades from retained geography."""
import os
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity
from valley_network import river_tree

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    terrain=max(HERE.glob('refine_r*/out/TERRAIN.json'),key=lambda p:int(p.parents[1].name.split('_r')[-1]))
    trial=load_json(terrain)
    with np.load(HERE/'survey_r1/out/GEOGRAPHY.npz') as f:
        box=f['bbox'];dry=f['dry'];wet=f['marine'];local=np.argwhere(dry|wet);coords=local+box[:2]
        active=wet[tuple(local.T)];share=f['hill_share'][tuple(local.T)]
        base=f['background'][tuple(local.T)];step=f['step_km']
    declared.require_inside('lp',box.tolist(),root=Path(os.environ['CEAROI_ROOT']))
    key=trial['saddle_treatment'][0]
    extras={}
    if 'area_scaled_tributaries' in key:
        from hill_streams import river_tree as shaped
        A,B,Z,T,aa,bb,proof=shaped(coords,active,share,step,base)
        extras=dict(start_hydrology=aa,end_hydrology=bb,
            attributes=['contributing_area_km2','head_distance_km','development_fraction','bank_half_width_km','incision_m'])
        assert proof==key['area_scaled_tributaries']
    else:
        A,B,Z,T,proof=river_tree(coords,active,share,step,base)
        assert proof==key['terrain_guided_tributaries']
    assert np.all(T<=Z) and np.min(T)==0.
    target=args.out/'TRIBUTARIES.npz'
    np.savez_compressed(target,start_native_yx=A/step,end_native_yx=B/step,start_bed_m=Z,end_bed_m=T,**extras)
    applied=proof.get('catchment_initiation_range_km2')
    threshold=np.clip(applied,1.55,3.5).tolist() if applied is not None else None
    write(args.out/'NETWORK.json',dict(status='PASS',controlled=proof,applied_initiation_range_km2=threshold,derived_from=trial['geography'],controls=file_identity(target),
        native_course_to_coast_km=trial['course_km'],terrain=file_identity(terrain)))
if __name__=='__main__':dispatch(main)
