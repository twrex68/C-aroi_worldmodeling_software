"""Resolve the LP basin place rulings and exercise physical basin corridor requests."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'mr27'))
from current_inputs import verify_inputs

PLACES = ('P11', 'P9', 'P12')


def lookup(args, data):
    reg = Registry(str(data), str(HERE.parents[1] / 'obligations/REGISTRY.json'))
    found = {}
    for basin in PLACES:
        spec, label = parse_place(reg, basin)
        result = reg.check(spec)
        found[basin] = dict(lookup=label, cells=result['cells'], hits=result['hits'],
                            unlocated=result['untested_ids'], unresolved=result['unresolved_route_corridors'])
        assert 'OBL-R127-1-' + basin in {r['obligation_id'] for r in result['hits']}
    (args.out / 'LOOKUP.json').write_text(json.dumps(found, indent=2)+'\n', encoding='utf-8')


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    verify_inputs()
    if args.out.parent.name.startswith('lookup_'):
        lookup(args, data)
    else:
        build(args, data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'work', 'out'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    args.work.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
