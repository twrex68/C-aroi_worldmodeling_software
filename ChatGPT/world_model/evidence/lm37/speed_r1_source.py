"""Prove exact faster field evaluation on two sizes of the actual 16/25 geography."""
import os
from pathlib import Path
from time import perf_counter

import numpy as np

from world_model.evidence.ht35.landform import fine_fields
from world_model.evidence.ph37.exact_hills import exact_hill_evaluation
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination'])
    plan=load_json(HERE/'plan_r2/out/PLAN.json')
    source=store/plan['geography'];assert file_identity(source)==plan['geography_identity']
    with np.load(source) as f:
        d={k:f[k] for k in f.files}
    box=d['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    coords=np.argwhere(d['dry']|d['marine'])+box[:2]
    marine=d['marine'][tuple((coords-box[:2]).T)]
    close=np.argsort(np.linalg.norm((coords-np.array(plan['seat']['native_core_yx']))*d['step'],axis=1))
    h,w=map(int,d['subdivision']);empty=np.zeros_like(d['hill_weight'])
    records=[]
    for count in (28,92):
        selected=np.unique(np.r_[close[:count//2],np.linspace(0,len(coords)-1,count-count//2).astype(int)])
        params=(coords,marine,d['hill_weight'],empty,empty,d['ordinary'],d['coast'],d['step'],box,h,w,selected)
        start=perf_counter();original=fine_fields(*params);baseline=perf_counter()-start
        start=perf_counter()
        with exact_hill_evaluation():
            accelerated=fine_fields(*params)
        seconds=perf_counter()-start
        np.testing.assert_array_equal(original[0],accelerated[0])
        np.testing.assert_array_equal(original[1],accelerated[1])
        assert original[2]==accelerated[2]
        for first,second in zip(original[3],accelerated[3]):
            np.testing.assert_array_equal(first,second)
        records.append(dict(native_cells=len(selected),fine_samples=len(selected)*h*w,exact_height=True,
            exact_lower_and_network=True,original_seconds=baseline,accelerated_seconds=seconds))
    files=[HERE.parent/'ph37/exact_hills.py',HERE.parent/'ph37/efficient_field.py',HERE.parent/'lh37/curve_bounds.py']
    write(args.out/'EXACT.json',dict(status='PASS',geometry=plan['geography_identity'],fixtures=records,
        code={str(f.relative_to(HERE.parent)):file_identity(f) for f in files}))

if __name__=='__main__':dispatch(main)
