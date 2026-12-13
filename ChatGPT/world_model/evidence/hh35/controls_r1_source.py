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
    terrain=sorted(HERE.glob('refine_r*/out/TERRAIN.json'))[-1]
    trial=load_json(terrain)
    with np.load(HERE/'survey_r1/out/GEOGRAPHY.npz') as f:
        box=f['bbox'];dry=f['dry'];wet=f['marine'];local=np.argwhere(dry|wet);coords=local+box[:2]
        active=wet[tuple(local.T)];share=f['hill_share'][tuple(local.T)]
        base=f['background'][tuple(local.T)];step=f['step_km']
    declared.require_inside('lp',box.tolist(),root=Path(os.environ['CEAROI_ROOT']))
    A,B,Z,T,proof=river_tree(coords,active,share,step,base)
    assert proof==trial['saddle_treatment'][0]['terrain_guided_tributaries']
    assert np.all(T<=Z) and np.min(T)==0.
    target=args.out/'TRIBUTARIES.npz'
    np.savez_compressed(target,start_native_yx=A/step,end_native_yx=B/step,start_bed_m=Z,end_bed_m=T)
    write(args.out/'NETWORK.json',dict(status='PASS',controlled=proof,derived_from=trial['geography'],controls=file_identity(target),
        native_course_to_coast_km=trial['course_km'],terrain=file_identity(terrain)))
if __name__=='__main__':dispatch(main)
