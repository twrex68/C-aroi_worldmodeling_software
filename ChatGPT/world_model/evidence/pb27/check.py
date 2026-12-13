"""Read back all D-115 assignments and the district builder's published mixed and homogeneous tiles."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np

from world_model.district_carver import execute, registered_level_targets
from world_model.lp_level_plain_bindings import AcceptedPlains, MASKS, MODEL
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


def verify(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    binding = args.root / 'ChatGPT/world_model/evidence/ra27/BINDING_INPUTS.json'
    assert declared.record()['declaration']['binding_inputs_sha256'] == file_identity(binding)['sha256']
    assert declared.record()['registry_sha256'] == load_json(binding)['registry_sha256']
    accepted = AcceptedPlains()
    controls = accepted.manifest
    with np.load(MODEL / MASKS[0],allow_pickle=False) as f:
        originals = {tuple(key):v for key,v in zip(f['block_yx'],f['cells'],strict=True)}
    sums = [0,0]
    for row in controls['blocks']:
        fields, provenance = accepted.window(row['bbox_yx'])
        raw = originals[row['row'],row['col']]
        np.testing.assert_array_equal(fields['accepted_level_plain'],raw==1)
        np.testing.assert_array_equal(fields['reserved_level_plain'],raw>1)
        rule, = provenance['treatments']
        assert (rule['eligible_cells'],rule['reserved_plain_cells']) == (row['ordinary_cells'],row['excluded_plain_cells'])
        assert rule['accepted_text']==row['accepted_text'] and rule['neighbours']==row['neighbours']
        sums[0] += rule['eligible_cells']
        sums[1] += rule['reserved_plain_cells']
    assert sums == [1559200,232260]
    visible = []
    for by,bx in [(12,59),(20,60),(24,74)]:
        item = accepted.blocks[by,bx]
        request = dict(schema='district-carver-lp-bindings-v1',operation='bind',native_bbox=item['bbox_yx'])
        path = args.work / f'block_{by}_{bx}.json'
        path.write_text(json.dumps(request),encoding='utf-8')
        output = args.out / f'b{by}_{bx}'
        state = execute(path,data,output)
        commit = load_json(output/'journal/commit-000001.json')
        with np.load(output/'journal'/commit['blob']['path'],allow_pickle=False) as f:
            active, reserved = f['accepted_level_plain'],f['reserved_level_plain']
            raw = originals[by,bx]
            np.testing.assert_array_equal(active,raw==1)
            np.testing.assert_array_equal(reserved,raw>1)
            assert not (active & (~f['land'] | (f['bound_bits']!=0) | (f['named_lake_id']!=0) |
                                  (f['mega_river_guide']!=0) | f['adjoining_plain_blend'] | (f['ruled_terrain_form']!=0))).any()
            water = int((~f['land']).sum())
            river = int(f['mega_river_guide'].sum())
        source = state['geography']['level_plain']
        _, weights = registered_level_targets(load_json(args.root/source['scalar_profile']))
        assert weights['profile_sha256']==source['scalar_profile_sha256'] and source['form']=='plains_level_interior_v1'
        rule, = source['treatments']
        assert rule['accepted_text']==item['accepted_text'] and state['accepted_level_plain_cells']==rule['eligible_cells']
        assert state['reserved_level_plain_cells']==rule['reserved_plain_cells'] and not state['real_unit_generated']
        if (by,bx)==(24,74):
            assert river>0 and state==execute(path,data,output,resume=True)
        visible.append(dict(id=item['id'],eligible=rule['eligible_cells'],reserved=rule['reserved_plain_cells'],
                            water=water,river_guide_cells=river,district=item['district']))
    result = dict(status='PASS',districts=16, reviewed_blocks=len(originals),eligible_cells=sums[0],reserved_cells=sums[1],
                  window_results=visible, mixed_window_resume_exact=True, accepted_manifest_sha256=provenance['manifest_sha256'],
                  mask_sha256=provenance['mask_sha256'],profile_sha256=source['scalar_profile_sha256'],
                  height_cells_generated=0)
    (args.out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ['root','work','out']:
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    for folder in [args.work,args.out]:
        folder.mkdir(parents=True,exist_ok=True)
    try:
        verify(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
