"""Export the verified northern guide controls and exercise ordinary district binding windows."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.obligations import declared

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'xp27'))
from current_inputs import BOX, verify_inputs


def run(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', BOX, root=root)
    verify_inputs()
    data = HERE/'north_r1/out/NORTHERN_SPINE.npz'
    check = json.loads((HERE/'northcheck_r1/out/NORTHERN_READBACK.json').read_bytes())
    assert sha256(data.read_bytes()).hexdigest() == check['payload_sha256']
    with np.load(data,allow_pickle=False) as payload:
        coordinates = payload['control_native_yx']
        stages, beds = payload['control_stage_m'], payload['control_bed_m']
    args.out.mkdir(exist_ok=True,parents=True)
    if args.out.parent.name.startswith('portable_'):
        table = dict(schema='lp-northern-guide-controls-v1', datum='planet_mean_sea_level',
                     source_sha256=check['payload_sha256'], columns=['y','x','water_surface_m','bed_elevation_m'],
                     rows=[[int(y),int(x),float(stage),float(bed)]
                           for (y,x),stage,bed in zip(coordinates,stages,beds,strict=True)])
        body = json.dumps(table,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n'
        (args.out/'CHANNEL_CONTROLS.json').write_bytes(body.encode())
        return
    from world_model.district_carver import execute
    cases = []
    for i,(node, (_,point)) in enumerate(check['nodes'].items()):
        y,x = point
        for radius in (1,4):
            box = [y-radius,x-radius,y+radius+1,x+radius+1]
            selected = ((coordinates[:,0]>=box[0]) & (coordinates[:,0]<box[2]) &
                        (coordinates[:,1]>=box[1]) & (coordinates[:,1]<box[3]))
            local = tuple((coordinates[selected]-box[:2]).T)
            label = f'n{i}_{radius}'
            request = args.work/(label+'.json')
            request.write_text(json.dumps(dict(schema='district-carver-lp-bindings-v1',operation='bind',
                                               native_bbox=box,include_northern_guide=True)),encoding='utf-8')
            folder = args.out/label
            execute(request,root,folder)
            blob, = (folder/'journal/blobs').glob('*.bin')
            with np.load(blob,allow_pickle=False) as a:
                for name, values in [('northern_guide_stage_m',stages),('northern_guide_bed_m',beds)]:
                    expected = np.full((2*radius+1,2*radius+1),np.nan)
                    expected[local]=values[selected]
                    np.testing.assert_array_equal(a[name],expected)
                    assert not np.any(np.isfinite(a[name]) & (a['named_lake_id']!=0))
                assert np.isfinite(a['northern_guide_stage_m'][radius,radius])
            cases.append(dict(node=node,bbox=box,guide_controls=int(selected.sum())))
    (args.out/'DISTRICT_NORTH.json').write_text(json.dumps(dict(requests=cases),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
