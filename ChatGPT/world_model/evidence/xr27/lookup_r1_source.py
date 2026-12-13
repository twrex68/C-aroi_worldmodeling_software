"""Translate the eight verified native masks into exact boxes for the existing place lookup."""
import argparse
import json
import os
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'pc27'))
from current_inputs import BOX, digest, read, verify_inputs
from world_model.obligations import declared


def rectangles(mask, top, left):
    active = {}
    result = []
    for y, row in enumerate(mask, top):
        edges = np.flatnonzero(np.diff(np.r_[False,row,False]))
        runs = {(int(x0)+left,int(x1)+left) for x0,x1 in edges.reshape(-1,2)}
        for x0,x1 in active.keys()-runs:
            result.append([active.pop((x0,x1)),x0,y,x1])
        for run in runs:
            active.setdefault(run,y)
    for (x0,x1), y0 in active.items():
        result.append([y0,x0,top+len(mask),x1])
    return sorted(result)


def extract(out):
    declared.require_inside('lp', BOX, root=Path(os.environ['CEAROI_ROOT']).resolve(strict=True))
    verify_inputs()
    prior = HERE.parent/'ir27'
    folder = prior/'locations_r1/out'
    locations = folder/'LOCATIONS.json'
    proof = read(prior/'check_r1/out/READBACK.json')
    assert digest(locations) == proof['locations_sha256'] and proof['dry_plain_cells'] == 21591
    rows = []
    for patch in read(locations)['locations']:
        source = folder/patch['file']
        assert digest(source) == patch['file_sha256']
        with np.load(source,allow_pickle=False) as fields:
            mask = fields['remaining']
            y,x,_,_ = fields['bbox'].tolist()
            boxes = rectangles(mask,y,x)
            rebuilt = np.zeros(mask.shape,np.uint8)
            for y0,x0,y1,x1 in boxes:
                rebuilt[y0-y:y1-y,x0-x:x1-x] += 1
            assert np.array_equal(mask,rebuilt) and int(mask.sum()) == patch['cells']
        rows.append(dict(block=patch['block'],instance=patch['instance'],cells=patch['cells'],
                         source_sha256=patch['file_sha256'],boxes=boxes))
    out.mkdir(exist_ok=True,parents=True)
    (out/'PATCH_LOCATORS.json').write_bytes((json.dumps(dict(locations_sha256=digest(locations),patches=rows),
        separators=(',',':'))+'\n').encode())


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('work','root','out'):
        p.add_argument('--'+key,type=Path,required=True)
    extract(p.parse_args().out)
