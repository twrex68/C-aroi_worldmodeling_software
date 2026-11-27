"""Bind the eight D-111 decisions to the independently checked native review masks."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np

from current_inputs import verify_inputs
from world_model.lp_ruled_terrain import BLOCK_WIDTH, FORM_NAMES, RuledTerrainPatches
from world_model.lp_terrain_bindings import NATIVE_SHAPE
from world_model.obligations import declared


HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent/'ir27'
CONTROL = REVIEW/'locations_r1/out/LOCATIONS.json'
CHECK = REVIEW/'check_r1/out/READBACK.json'
REVIEW_SHA = '6ab9a55e5bbde45ca631eb3a93eefd85aed7b70bab47a04844673bf8d38b771e'
CHECK_SHA = 'cf60eb1fe859d2173c56619f84af855f49a1f480c8bc977de49bbd213b491489'
FORMS = {(16,25):1, (19,58):2, (19,59):2, (19,63):3, (22,53):3, (35,55):4, (35,65):3, (43,32):2}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(mask):
    result = []
    for y,row in enumerate(mask):
        edges = np.flatnonzero(np.diff(np.pad(row,(1,1))))
        if len(edges):
            result.append([y,edges.reshape(-1,2).tolist()])
    return result


def build(root):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',[0,0,*NATIVE_SHAPE],root=data)
    verify_inputs()
    assert digest(CONTROL) == REVIEW_SHA and digest(CHECK) == CHECK_SHA
    proof = json.loads(CHECK.read_bytes())
    assert proof['locations_sha256'] == REVIEW_SHA and proof['dry_plain_cells'] == 21591
    locations = json.loads(CONTROL.read_bytes())['locations']
    assert set(FORMS) == {tuple(loc['block']) for loc in locations} and len(locations) == proof['patches'] == 8
    reg_path = root/'ChatGPT/world_model/obligations/REGISTRY.json'
    registry_sha = declared.record()['registry_sha256']
    assert digest(reg_path) == registry_sha
    registry = {r['obligation_id']:r for r in json.loads(reg_path.read_bytes())['obligations']}
    blocks = []
    for loc in locations:
        by,bx = loc['block']
        y,x = by*BLOCK_WIDTH,bx*BLOCK_WIDTH
        oid = f'OBL-D111-PATCH-{by}-{bx}'
        row = registry[oid]
        assert row['status'] == 'CURRENT' and (root/row['source_file']).resolve() == HERE/'RULING.md'
        path = CONTROL.parent/loc['file']
        assert path.parent == CONTROL.parent and digest(path) == loc['file_sha256']
        with np.load(path,allow_pickle=False) as crop:
            top,left,bottom,right = crop['bbox']
            raw = crop['remaining']
            assert raw.dtype == np.bool_ and raw.shape == (bottom-top,right-left)
            mask = raw[y-top:y-top+BLOCK_WIDTH,x-left:x-left+BLOCK_WIDTH]
            assert mask.shape == (BLOCK_WIDTH,BLOCK_WIDTH) and int(mask.sum()) == loc['cells'] == int(raw.sum())
            rows = encode(mask)
        blocks.append(dict(block_y=by,block_x=bx,instance=loc['instance'],form_code=FORMS[by,bx],
                           cells=loc['cells'],obligation=oid,rows=rows,source_crop_sha256=loc['file_sha256']))
    document = dict(schema='lp-ruled-terrain-patches-v1',authority='D-111',codes=FORM_NAMES,
                    native_shape=list(NATIVE_SHAPE),block_width=BLOCK_WIDTH,native_cells=sum(b['cells'] for b in blocks),
                    blocks=blocks,registry_sha256=registry_sha,ruling_sha256=digest(HERE/'RULING.md'),
                    review_sha256=REVIEW_SHA,review_readback_sha256=CHECK_SHA)
    RuledTerrainPatches(document)
    return document


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('work','root','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        doc = build(args.root)
        (args.out/'PATCHES.json').write_bytes((json.dumps(doc,separators=(',',':'))+'\n').encode())
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
