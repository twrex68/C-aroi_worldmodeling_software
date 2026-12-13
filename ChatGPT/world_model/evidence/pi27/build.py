"""Build both P9 fin relief brackets and repeat each at two clipped tile sizes."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.lp_isthmus_valley import BOX, SCHEMA
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
MANIFEST = HERE.parent/'lp27/BINDING_INPUTS.json'


def inputs(data):
    declared.require_inside('lp', BOX, root=data)
    manifest = load_json(MANIFEST)
    record = declared.record()
    assert file_identity(MANIFEST)['sha256'] == record['declaration']['binding_inputs_sha256']
    assert record['registry_sha256'] == manifest['registry_sha256'] == file_identity(MODEL/'obligations/REGISTRY.json')['sha256']
    for rel, digest in manifest['files'].items():
        assert file_identity(ROOT/rel)['sha256'] == digest, rel
    for rel, digest in manifest['external_source'].items():
        assert file_identity(data/rel)['sha256'] == digest, rel


def load_output(folder):
    journal = folder/'journal'
    commit = load_json(journal/'commit-000001.json')
    blob = journal/commit['blob']['path']
    assert file_identity(blob) == {k:commit['blob'][k] for k in ('sha256','bytes')}
    with np.load(blob, allow_pickle=False) as data:
        return commit['state'], {k:data[k] for k in data.files}


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    inputs(data)
    records = []
    for index, relief in enumerate((750.,1500.)):
        p = dict(schema=SCHEMA, summit_relief_trial_m=relief, valley_half_width_km=12., native_bbox=None)
        def build(name, box):
            request = args.work/(name+'.json')
            request.write_text(json.dumps(dict(p,native_bbox=box)),encoding='utf-8')
            result = execute(request,data,args.out/name)
            state, fields = load_output(args.out/name)
            assert result == state
            return state, fields
        name = f'{index}f'
        state, fields = build(name, None)
        original = fields['raw_route_yx']
        center = original[len(original)//2]
        cuts = []
        for radius, suffix in ((5,'s'),(12,'l')):
            box = [int(center[0]-radius),int(center[1]-radius),int(center[0]+radius+1),int(center[1]+radius+1)]
            cut, clipped = build(f'{index}{suffix}',box)
            assert cut['native_bbox'] == box and cut['system_bbox'] == BOX
            roi = np.s_[box[0]-BOX[0]:box[2]-BOX[0],box[1]-BOX[1]:box[3]-BOX[1]]
            for key, full in fields.items():
                np.testing.assert_array_equal(clipped[key],full if key.startswith('raw_route_') else full[roi],strict=True)
            cuts.append(dict(window=box,path=f'{index}{suffix}'))
        records.append(dict(folder=name,trial_relief_m=relief,tiles=cuts,**{k:state[k] for k in
            ('finite_cells','source_cells_in_trial','length_km','raw_stations','source_yx','shore_yx','rough_route_cells')}))
    (args.out/'BUILD.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')


def main(worker):
    parser = argparse.ArgumentParser()
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        worker(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise


if __name__ == '__main__':
    main(run)
