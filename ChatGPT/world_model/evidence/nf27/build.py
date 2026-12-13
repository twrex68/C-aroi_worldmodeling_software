"""Build all northern fairway sections in bounded strips and retain the cargo tracks."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.lp_north_waterway import load_north, north_sections
from world_model.lp_waterway import SCHEMA, SPACING_M, sectional_clearance
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import BOX, verify_inputs


def write(path, data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')


def spans(wet, center):
    left = np.cumprod(wet[:,center::-1],axis=1).sum(axis=1)
    right = np.cumprod(wet[:,center:],axis=1).sum(axis=1)
    return np.maximum(0,left+right-2)*SPACING_M


def run(args):
    native = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=native)
    bindings = verify_inputs()
    result = dict(schema='lp-northern-fairway-build-v1',source_registry=bindings['registry_sha256'],
                  reaches=[],strips=[],station_spacing_m=SPACING_M,sampling_half_width_m=4000,
                  pass_depth_trial_m=5.,stage_rule='Common geographic stage fit, level maneuvering cores, signed lake precedence',
                  width_rule='Contiguous known wet sample centres. Lower bound at the edge of the 8 km strip.')
    args.work.mkdir(parents=True,exist_ok=True)
    for leg, course in enumerate(load_north(native)):
        count = math.ceil(course.chainage_m[-1]/SPACING_M)+1
        collected = defaultdict(list)
        folds = quads = unsupported = 0
        for first in range(0,count,240):
            # Include one preceding section so quads across every batch seam are tested.
            start = max(0, first-1)
            fields = north_sections(course,start,min(first+240,count))
            check = sectional_clearance(fields,course.cargo,course.width_floor_m)
            folds += check['folded_cargo_corridor_quads']
            quads += check['corridor_quads_tested']
            begin = first-start
            zero = len(fields['offset_m'])//2
            for k in ('station_index','chainage_m'):
                collected[k].append(fields[k][begin:])
            for k in ('native_y','native_x','wet','stage_m','bed_m','named_lake_id'):
                collected[k].append(fields[k][begin:,zero-1:zero+2].copy())
            wet = fields['wet'][begin:]
            depth = (fields['stage_m']-fields['bed_m'])[begin:]
            unsupported += int(np.count_nonzero(fields['source_water'][begin:] & ~wet))
            collected['wet_span_m'].append(spans(wet,zero))
            collected['depth_span_m'].append(spans(wet & (depth>=5.),zero))
            collected['left_edge_wet'].append(wet[:,0])
            collected['right_edge_wet'].append(wet[:,-1])
        tracks = {k:np.concatenate(v) for k,v in collected.items()}
        tracks['offset_m'] = np.array([-50.,0.,50.])
        path = args.out/f'leg{leg}.npz'
        np.savez_compressed(path,**tracks)
        depth = tracks['stage_m']-tracks['bed_m']
        required = check['required_width_m']
        result['reaches'].append(dict(id=leg,source=course.name[0],destination=course.name[1],
            length_km=course.chainage_m[-1]/1000,stations=count,archive=path.name,
            sha256=sha256(path.read_bytes()).hexdigest(),folded_central_quads=folds,central_quads=quads,
            minimum_wet_span_m=float(tracks['wet_span_m'].min()),required_width_m=required,
            minimum_depth_span_m=float(tracks['depth_span_m'].min()),minimum_track_depth_m=float(np.nanmin(depth)),
            track_missing_samples=int(np.count_nonzero(~np.isfinite(depth))),unknown_wet_samples=unsupported,
            failed_clearance_rows=int(np.count_nonzero(tracks['depth_span_m']<required)),
            downstream_center_rises=int(np.count_nonzero(np.diff(tracks['stage_m'][:,1])>1e-7))))
        for label, window in [(f'f{leg}',[0,21]),(f't{leg}',[count-21,count])]:
            profile = dict(schema=SCHEMA,waterway='northern',reach=leg,station_cells=window)
            filename = args.work/(label+'.json')
            write(filename,profile)
            state = execute(filename,native,args.out/label)
            result['strips'].append(dict(label=label,request=profile,cargo=state['cargo']))
            if label=='f0':
                assert execute(filename,native,args.out/label,resume=True)==state
        if leg==0:
            profile = dict(schema=SCHEMA,waterway='northern',reach=leg,station_cells=[5,16])
            filename = args.work/'small.json'
            write(filename,profile)
            state = execute(filename,native,args.out/'small')
            result['strips'].append(dict(label='small',request=profile,cargo=state['cargo']))
        write(args.out/'BUILD.json',result)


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
