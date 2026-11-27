"""Reconstruct the eight review masks and their face counts from the saved native fields."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import label

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'pc27'))
from current_inputs import BOX, digest, read, verify_inputs
from world_model.obligations import declared


def check(out):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=data)
    verify_inputs()
    root = HERE/'locations_r1/out'
    locations = read(root/'LOCATIONS.json')
    screen = HERE.parent/'pc27/steep_r1/out/STEEP_REVIEW.json'
    assert locations['screen_sha256'] == digest(screen)
    target = {(r['block_y'],r['block_x']):r['remaining_plain_cells']
              for r in read(screen)['blocks'] if r['remaining_plain_cells']}
    seen = {}
    for owner in locations['locations']:
        address = tuple(owner['block'])
        assert address not in seen
        path = root/owner['file']
        assert digest(path) == owner['file_sha256']
        with np.load(path,allow_pickle=False) as fields:
            top,left,bottom,right = fields['bbox']
            by,bx = address
            sy,sx = by*96-top,bx*96-left
            inside = np.zeros((bottom-top,right-left),bool)
            inside[sy:sy+96,sx:sx+96] = True
            mask = inside & fields['dry'] & fields['ledger_land'] & (fields['partition_class'] == 12)
            for key in ('geology_bits','rough_id','range_id','island_id','named_lake','lake_country','raised'):
                mask &= (fields[key] == 0)
            assert np.array_equal(mask,fields['remaining']) and np.array_equal(inside,fields['core'])
            assert int(mask.sum()) == owner['cells'] == target[address]
            components,n = label(mask)
            sizes = sorted(np.bincount(components.ravel())[1:].tolist(),reverse=True)
            assert n == owner['components'] and sizes == owner['component_sizes']
            classes = fields['context']
            yc,xc = np.nonzero(mask)
            total = Counter()
            for direction,dy,dx in [('north',-1,0),('east',0,1),('south',1,0),('west',0,-1)]:
                y,x = yc+dy,xc+dx
                code = classes[y[~mask[y,x]], x[~mask[y,x]]]
                counts = Counter(locations['context_legend'][str(int(v))] for v in code)
                assert counts == owner['directional_faces'][direction]
                total.update(counts)
            assert total == owner['exclusive_face_counts'] and total.total() == owner['boundary_faces']
            seen[address] = int(mask.sum())
    assert seen == target and sum(seen.values()) == 21591
    out.mkdir(parents=True,exist_ok=True)
    (out/'READBACK.json').write_text(json.dumps(dict(locations_sha256=digest(root/'LOCATIONS.json'),patches=len(seen),
        dry_plain_cells=sum(seen.values()),verified_fields=['source ids','eligible native cells','component areas in cells',
        'all four directional edge counts','neighbour classes']),indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('work','root','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    check(parser.parse_args().out)
