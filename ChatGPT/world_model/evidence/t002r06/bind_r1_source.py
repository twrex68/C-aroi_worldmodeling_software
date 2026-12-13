"""Materialize the signed geographic controls alongside four immutable tile journals."""
import argparse
from pathlib import Path

import numpy as np

from world_model.harness.replay_release import digest, require
from world_model.harness.tile_repair_release import D
from world_model.obligations import declared
from world_model.safe_io import write_new_json
from world_model.saved_tile_controls import TileInput


def run(root, out):
    gate = declared.record()
    for region in gate['regions']:
        declared.require_inside('lp',region['bbox'],root=root)
    reader = TileInput(root)
    require(gate['tile_input_sha256']==digest(D/'TILE_INPUT.json'),'Wrong admitted input')
    windows = []
    for name, receipt in zip(('P12','P14'),gate['tile_windows'],strict=True):
        box = receipt['bbox']
        fields = reader.fields(box)
        cases = reader.window_cases(box,fields)
        require(cases==receipt['cases'],'Live saved strips disagree with admitted strips')
        file = out/(name+'.npz')
        with file.open('xb') as stream:
            np.savez_compressed(stream, **fields)
        windows.append(dict(bbox=box,file=file.name,sha256=digest(file),cases=cases,footprints=receipt['footprints']))
    write_new_json(out/'BOUND.json',dict(schema='lp-bound-trunk-tiles-v1',tile_input_sha256=gate['tile_input_sha256'],
        controls=reader.spec,cases=reader.index['cases'],windows=windows))
    print('Bound two native windows at both spans.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for arg in ('root','work','out'):
        p.add_argument('--'+arg,type=Path,required=True)
    args=p.parse_args()
    run(args.root,args.out)
