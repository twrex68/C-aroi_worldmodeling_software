"""Construct common water and wet beds at all five inland turns, including cropped replay."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.lp_north_waterway import load_north
from world_model.lp_waterway import SCHEMA
from world_model.obligations import declared
from world_model.safe_io import file_identity

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import BOX, verify_inputs


def grid(args,data,i,span,label):
    profile = dict(schema=SCHEMA,waterway='northern_turn',node=i,half_span_m=span)
    request = args.work/(label+'.json')
    request.write_text(json.dumps(profile),encoding='utf-8')
    state = execute(request,data,args.out/label)
    folder = args.out/label/'journal'
    record = json.loads((folder/'commit-000001.json').read_bytes())
    blob = folder/record['blob']['path']
    assert record['state']==state and file_identity(blob)['sha256']==record['blob']['sha256']
    with np.load(blob,allow_pickle=False) as datafile:
        fields = {k:datafile[k] for k in datafile.files}
    return state,fields


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=data)
    manifest = verify_inputs()
    args.work.mkdir(parents=True,exist_ok=True)
    courses = load_north(data)
    field = courses[0].common_stage
    anchor_errors = []
    for course in courses:
        fit = field.evaluate(*course.native_yx.T)
        offset = float(np.abs(fit-course.stages_m).max())
        assert offset<1.e-7, (course.name,offset)
        anchor_errors.append(offset)
    nodes = []
    for i,node in enumerate(field.nodes):
        state,outer = grid(args,data,i,500,f'j{i}')
        _,inner = grid(args,data,i,150,f'k{i}')
        mid = len(outer['east_m'])//2
        crop = slice(mid-3,mid+4)
        for k,v in inner.items():
            subset = outer[k][crop] if v.ndim==1 else outer[k][crop,crop]
            np.testing.assert_array_equal(v,subset)
        e,n = np.meshgrid(outer['east_m'],outer['north_m'])
        manoeuvre = np.hypot(e,n)<=125.
        assert outer['wet'][manoeuvre].all()
        depth = outer['stage_m']-outer['bed_m']
        assert (depth[manoeuvre]>=5.).all()
        assert np.max(np.abs(outer['stage_m'][manoeuvre]-node.level_m))<1.e-8
        nodes.append(dict(node=i,label=f'j{i}',crop=f'k{i}',name=node.name,stage_m=node.level_m,
                          native_yx=node.native_yx.tolist(),level_samples=int(manoeuvre.sum()),
                          minimum_level_disk_sample_depth_m=float(depth[manoeuvre].min()),
                          nested_exact=True,turn_core_area_m2=float(np.pi*state['level_core_radius_m']**2)))
    result = dict(status='PASS',nodes=nodes,registry_sha256=manifest['registry_sha256'],
                  maximum_guide_anchor_stage_errors_m=anchor_errors,guide_stations=sum(len(c.native_yx) for c in courses),
                  method='Shared geographic evaluations, independently signed depth grids, cropped whole-cell equality.')
    (args.out/'JOINS.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')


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
