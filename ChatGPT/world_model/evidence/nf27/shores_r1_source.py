"""Build the three level fairway handoffs between native guide ports and their lakes."""
import argparse
import json
import math
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.lp_north_waterway import lake_approach, load_north
from world_model.lp_waterway import SCHEMA, SPACING_M
from world_model.lp_named_lake_controls import LAKE_IDS
from world_model.obligations import declared
from world_model.safe_io import file_identity

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import BOX, verify_inputs


def run(args):
    native = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=native)
    bindings = verify_inputs()
    courses = load_north(native)
    args.work.mkdir(parents=True,exist_ok=True)
    rows = []
    for leg in (0,2,3):
        approach = lake_approach(courses[leg])
        lake = approach.name[1]
        count = math.ceil(approach.chainage_m[-1]/SPACING_M)+1
        request = dict(schema=SCHEMA,waterway='northern_lake_approach',reach=leg,station_cells=[0,count])
        label = f'ca{leg}'
        profile = args.work/(label+'.json')
        profile.write_text(json.dumps(request),encoding='utf-8')
        entry = args.out/label
        state = execute(profile,native,entry)
        receipt = json.loads((entry/'journal/commit-000001.json').read_bytes())
        blob = entry/'journal'/receipt['blob']['path']
        assert file_identity(blob)['sha256']==receipt['blob']['sha256'] and receipt['state']==state
        with np.load(blob,allow_pickle=False) as cells:
            m = len(cells['offset_m'])//2
            centre = np.stack((cells['native_y'][:,m],cells['native_x'][:,m]),axis=1)
            np.testing.assert_allclose(centre[[0,-1]],approach.native_yx,rtol=0,atol=1.e-8)
            assert cells['named_lake_id'][0,m]==0 and cells['named_lake_id'][-1,m]==LAKE_IDS[lake]
            assert cells['wet'][:,m-1:m+2].all()
            depth = cells['stage_m'][:,m-1:m+2]-cells['bed_m'][:,m-1:m+2]
            assert (cells['stage_m'][:,m-1:m+2]==approach.stages_m[0]).all()
            assert np.min(depth)>=5. and state['cargo']['sectional_pass']
        rows.append(dict(lake=lake,label=label,request=request,native_endpoints=approach.native_yx.tolist(),
                         length_m=approach.chainage_m[-1],trial_track_min_depth_m=float(depth.min()),
                         stage_m=float(approach.stages_m[0]),cargo=state['cargo']))
    output = dict(schema='lp-northern-shore-fairways-v1',source_registry=bindings['registry_sha256'],approaches=rows)
    (args.out/'SHORE_BUILD.json').write_text(json.dumps(output,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
