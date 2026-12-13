"""Read the D-111 district results back against the reviewed native source masks and D-110 journals."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy.ndimage import label

from current_inputs import digest, verify_inputs
from current_table import BBOX, BP, FORMS, HERE, LOCATIONS, LOCATIONS_SHA, PC, RULES, checked_json, reviewed_masks
from world_model.district_carver import execute
from world_model.obligations import declared


RETENTION_SHA = '58d040ead3b0d66087d4b0173e3df8549f1ebbc8abe31daf8741d566c45bdb38'


def journal(path):
    commit = json.loads(path.read_bytes())
    state = commit['state']
    signature = json.dumps(state,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    assert sha256(signature).hexdigest() == commit['signature'], path
    payload = path.parent/commit['blob']['path']
    assert payload.stat().st_size == commit['blob']['bytes'] and digest(payload) == commit['blob']['sha256']
    with np.load(payload,allow_pickle=False) as archive:
        fields = {name:archive[name] for name in archive.files}
    return state,fields,payload


def expected_forms(masks,box):
    """Project each independent 96-cell-wide reviewed mask onto this native request."""
    top,left,bottom,right = box
    expected = np.zeros((bottom-top,right-left),np.uint8)
    for (by,bx),mask in masks.items():
        y,x = by*BP,bx*BP
        a,b,c,d = max(y,top), max(x,left), min(y+BP,bottom), min(x+BP,right)
        if a<c and b<d:
            expected[a-top:c-top,b-left:d-left] = mask[a-y:c-y,b-x:d-x]
    return expected


def current(args, native, masks, controls, name, box):
    declared.require_inside('lp',box,root=native)
    profile = {'schema':'district-carver-lp-bindings-v1','operation':'bind','native_bbox':box}
    path = args.work/(name+'.json')
    path.write_text(json.dumps(profile),encoding='utf-8')
    case = args.out/name
    result = execute(path,native,case)
    state,fields,_ = journal(case/'journal/commit-000001.json')
    assert state == result and state['request'] == profile and state['outline_authority'] == 'D-110'
    assert state['layer_controls'] == controls and not state['real_unit_generated']
    form = fields['ruled_terrain_form']
    assert form.dtype == np.uint8
    np.testing.assert_array_equal(form,expected_forms(masks,box))
    assert {int(k):v for k,v in state['ruled_terrain_codes'].items()} == FORMS
    assert state['ruled_terrain_cells'] == {name:int((form == code).sum()) for code,name in FORMS.items()}
    assert state['geography']['ruled_terrain_patches'] == controls['ruled_terrain_patches']
    assert not np.any((form != 0) & (~fields['land'] | (fields['bound_bits'] != 0) | fields['adjoining_plain_blend']))
    return fields


def inherited(args,native,masks,controls):
    inventory = {r['path']:r['sha256'] for r in checked_json(PC/'checkpoint/RETENTION.json',RETENTION_SHA)['files']}
    original = PC/'entry_r1/out'
    passed = []
    blend_cells = 0
    lakes = {}
    for record in sorted(original.glob('*/journal/commit-000001.json')):
        name = record.parents[1].name
        assert digest(record) == inventory[record.relative_to(args.root).as_posix()]
        state,before,payload = journal(record)
        assert digest(payload) == inventory[payload.relative_to(args.root).as_posix()]
        box = state['request']['native_bbox']
        after = current(args,native,masks,controls,'prior_'+name,box)
        for key,expected in before.items():
            np.testing.assert_array_equal(after[key],expected,strict=True)
        if name in {'b19_64','b20_62','b20_63','b36_48','b44_22'}:
            blend_cells += int(before['adjoining_plain_blend'].sum())
        if name.startswith('lake_'):
            lake = name.removeprefix('lake_')
            valid = before['named_lake_id'] == state['named_lake_codes'][lake]
            stages = np.unique(after['design_stage_m'][valid]).tolist()
            assert stages == [dict(wuran=874.776, osul=853.440, carrand=914.400, saral=1280.160)[lake]]
            lakes[lake] = stages[0]
        passed.append(name)
    assert len(passed) == 21 and blend_cells == 4004 and len(lakes) == 4
    assert {'coarse_fjord_only','fine_fjord_only','coarse_rift_only','fine_rift_only','uplift_fjord','water_in_fine'} <= set(passed)
    return dict(windows=passed,verified_blend_cells=blend_cells,shore_stages_m=lakes)


def verify(args):
    native = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BBOX,root=native)
    manifest = verify_inputs()
    table_path = HERE/'current_r1/out/BLOCK_BINDINGS.json'
    summary = json.loads((table_path.parent/'TERRAIN_SUMMARY.json').read_bytes())
    table = checked_json(table_path,summary['block_table_sha256'])
    assert summary['registry_sha256'] == manifest['registry_sha256']
    controls = table['numeric_controls']
    navigation = controls['navigation']
    cargo = navigation['cargo_passing']
    assert cargo['maximum_length_m'] == 24.384 and cargo['maximum_beam_m'] == 9.144
    assert cargo['minimum_simultaneous_vessels'] >= 2
    assert navigation['propulsion_reference']['upstream_passage_required']
    hierarchy = navigation['connector_hierarchy']
    assert hierarchy['narrowest_connector'] == ['saral','carrand'] and hierarchy['strict_water_width_lower_bound_m'] == 1000
    assert hierarchy['northern_relative_size'] == 'much wider and deeper'
    assert navigation['boat_barrier'] == 'sea_facing_falls' and navigation['both_directions']

    masks = reviewed_masks()
    locs = checked_json(LOCATIONS,LOCATIONS_SHA)['locations']
    rows = {tuple(r[:2]):dict(zip(table['columns'],r,strict=True)) for r in table['rows']}
    results = []
    rift_faces = 0
    pocket_cells = 0
    for location in locs:
        address = tuple(location['block'])
        by,bx = address
        code,count = RULES[address]
        block_id = f'b{by}_{bx}'
        source = LOCATIONS.parent/location['file']
        assert digest(source) == location['file_sha256']
        assert rows[address]['ruled_terrain_cells_by_code'] == [[code,count]]
        with np.load(source,allow_pickle=False) as crop:
            box = crop['bbox'].tolist()
            large = current(args,native,masks,controls,block_id,box)
            form = large['ruled_terrain_form']
            for key,old in [('land','dry'),('bound_bits','geology_bits'),('named_lake_id','named_lake'),
                            ('adjoining_plain_weights','adjoining_plain_weights')]:
                np.testing.assert_array_equal(large[key],crop[old])
            target = crop['remaining']
            np.testing.assert_array_equal(crop['core'] & (form == code),target)
            if address == (35,55):
                # Count every cardinal edge between the exact ruled patch and the detailed floor.
                y,x = np.nonzero(target)
                floor = large['rift_floor']
                rift_faces = sum(int(floor[y+dy,x+dx].sum()) for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)))
                assert rift_faces == 160 and not np.any(floor[target])
            if address == (16,25):
                groups,n = label(target)
                assert n == 2
                sizes = np.bincount(groups.ravel())[1:]
                small_group = groups == 1+int(np.argmin(sizes))
                pocket_cells = int(small_group.sum())
                assert pocket_cells == 75 and (form[small_group] == code).all()
            py,px = np.argwhere(target)[count//2].tolist()
            local = np.s_[py-3:py+4,px-3:px+4]
            y,x = py+box[0], px+box[1]
            inside = [y-3,x-3,y+4,x+4]
            inner = current(args,native,masks,controls,block_id+'_inner',inside)
            for k in large:
                np.testing.assert_array_equal(large[k][local],inner[k],strict=True)
        results.append(dict(instance=location['instance'],block=[by,bx],ruled_form_code=code,matched_cells=count,nested_bbox=inside))

    y,x = 19*BP,59*BP
    seam = current(args,native,masks,controls,'shared_19_58_59',[y,x-3,y+BP,x+3])['ruled_terrain_form']
    shared = int(((seam[:,2] == 2) & (seam[:,3] == 2)).sum())
    assert shared == 5
    earlier = inherited(args,native,masks,controls)
    return dict(registry_sha256=manifest['registry_sha256'],block_table_sha256=digest(table_path),
        ruled_cells=sum(r['matched_cells'] for r in results),reviewed_blocks=results,
        production_windows=2*len(results)+1+len(earlier['windows']),same_form_shared_faces=shared,
        preserved_rift_floor_contact_faces=rift_faces,isolated_lone_mountain_cells=pocket_cells,
        d110_readback=earlier,navigation_authority=navigation['authority'],all_journal_signatures_and_blobs_verified=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        (args.out/'ENTRY_CHECK.json').write_text(json.dumps(verify(args),indent=2)+'\n',encoding='utf-8')
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
