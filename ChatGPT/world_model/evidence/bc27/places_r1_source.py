"""Read standing rulings for the other direct outlets and test each physical receiving leg."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place
from world_model.safe_io import file_identity, load_json, resolve_asset

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs

CASES = (('P11',0),('P9',0),('P12',0),('P14',0),('L5',0),('L4',0),('L4',1),
         ('P6',0),('L1',0),('L3',0),('L7',0),('P1',0),('P4',0),('P7',0))


def lookup(args,data):
    reg = Registry(str(data), str(HERE.parents[1]/'obligations/REGISTRY.json'))
    lookups = {}
    for basin in dict(CASES):
        spec, label = parse_place(reg, basin)
        result = reg.check(spec)
        lookups[basin] = dict(lookup=label, hits=result['hits'], cells=result['cells'],
                              unlocated=result['untested_ids'], unresolved=result['unresolved_route_corridors'])
        assert any(r['obligation_id'] in ('OBL-R127-1-'+basin,'OBL-R128-1-'+basin)
                   for r in result['hits'])
    (args.out/'LOOKUP.json').write_text(json.dumps(lookups,indent=2)+'\n',encoding='utf-8')


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    verify_inputs()
    if args.out.parent.name.startswith('places_'):
        lookup(args,data)
    else:
        qualify(args,data)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'):
        parser.add_argument('--'+k, type=Path, required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    args.work.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
