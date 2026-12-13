"""Read four true shoreline district windows and reopen their checkpointed elevation inputs."""
import argparse
import json
import os
import tempfile
import traceback
from pathlib import Path

import numpy as np
from world_model.district_carver import execute
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.obligations import declared
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent


def main(root,work,out):
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    readback=[]
    for name,code in LAKE_IDS.items():
        with np.load(HERE/'ring_r1/out'/(name+'.npz'),allow_pickle=False) as z:
            idx=int(np.argmin(z['shore_distance_km']))
            at=z['native_yx'][idx].astype(int)
            target=z['regional_height_m'][idx]
        previous={}
        for radius in (4,9):
            box=[*map(int,at-radius),*map(int,at+radius)]
            profile=work/(name+str(radius)+'.json')
            outpath=work/(name+str(radius))
            profile.write_text(json.dumps(dict(schema='district-carver-lp-bindings-v1',operation='bind',
                               native_bbox=box,include_lake_plain_grades=True)),encoding='utf-8')
            state=execute(profile,root,outpath)
            assert execute(profile,root,outpath,resume=True)==state
            committed=load_json(outpath/'journal/commit-000001.json')['blob']['path']
            with np.load(outpath/'journal'/committed,allow_pickle=False) as f:
                solid=f['land']
                height=f['named_lake_plain_regional_ground_m']
                owner=f['named_lake_plain_owner']
                assert owner[radius,radius]==code and height[radius,radius]==target
                assert np.isfinite(height[owner>0]).all() and np.isnan(height[owner==0]).all()
                assert solid[owner>0].all() and (f['named_lake_id']==code).any()
                assert np.isnan(height[f['named_lake_id']>0]).all()
                arrays={k:f[k] for k in ('named_lake_plain_regional_ground_m','named_lake_plain_owner','design_bed_m','design_stage_m')}
                if previous:
                    for k in arrays:
                        np.testing.assert_equal(arrays[k][5:-5,5:-5],previous[k])
                previous=arrays
                readback.append(dict(lake=name,native_bbox=box,lake_cells=int((f['named_lake_id']==code).sum()),
                                     plain_cells=int((owner==code).sum()),resume='exact'))
    (out/'BOUND.json').write_text(json.dumps(dict(status='PASS',windows=readback),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):
        p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:
        with tempfile.TemporaryDirectory(dir=a.work) as temp:
            main(Path(os.environ['CEAROI_ROOT']),Path(temp),a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
