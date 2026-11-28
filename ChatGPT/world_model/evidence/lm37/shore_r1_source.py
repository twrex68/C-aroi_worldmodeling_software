"""Check the actual 16/25 coast at production and finer independent sampling."""
import os
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree

from world_model.evidence.lh37.ordinary_shore import refine
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    source=store/plan['geography']
    assert file_identity(source)==plan['geography_identity']
    with np.load(source) as f:
        box=f['bbox'];coords=np.argwhere(f['dry']|f['marine'])+box[:2]
        is_marine=f['marine'][tuple((coords-box[:2]).T)];step=f['step']
        h,w=map(int,f['subdivision']);base=f['regional']
    declared.require_inside('lp',box.tolist(),root=root)
    water=cKDTree(coords[is_marine])
    pick=water.query(coords,p=np.inf)[0]<=4
    local_coords=coords[pick];wet_centres=is_marine[pick]
    bg=base[tuple((local_coords-box[:2]).T)]
    reports=[]
    for ny,nx in ((h,w),(2*h+1,2*w+1)):
        height=np.broadcast_to(bg[:,None,None],(len(bg),ny,nx)).copy()
        height[wet_centres]=0.
        fine_wet,metrics=refine(root,height,local_coords,wet_centres,step,seed=16250106)
        assert metrics['all_native_centres_exact'] and metrics['all_wet_connected_to_a_mapped_marine_centre']
        assert np.all(height[fine_wet]==0.) and np.all(height[~fine_wet]>0.)
        reports.append(dict(subdivision=[ny,nx],fine_samples=int(height.size),wet_samples=int(fine_wet.sum()),**metrics))
    write(args.out/'SHORE.json',dict(status='PASS',geometry=plan['geography_identity'],trials=reports,
        source_code=file_identity(HERE.parent/'lh37/ordinary_shore.py')))

if __name__=='__main__':dispatch(main)
