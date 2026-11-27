"""Publish the current LP block inventory for the eight D-111 terrain rulings."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np

from current_inputs import digest, verify_inputs
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared


HERE = Path(__file__).resolve().parent
IR = HERE.parent/'ir27'
PC = HERE.parent/'pc27'
sys.path.append(str(HERE.parent/'bd27'))
from block_sources import BBOX, BP, Sources
from build_blocks import registry_blocks


TABLE = PC/'current_r1/out/BLOCK_BINDINGS.json'
TABLE_SHA = 'e92cd0ad8cdbb4be1a82516ba164be1c9ca4b02ef24e4b404ee834b09e018001'
STEEP = PC/'steep_r1/out/STEEP_REVIEW.json'
STEEP_SHA = '5680b3c13bb8778b976f27ad4cb58c79236587918e2f5fbf56021b013f204cdb'
LOCATIONS = IR/'locations_r1/out/LOCATIONS.json'
LOCATIONS_SHA = '6ab9a55e5bbde45ca631eb3a93eefd85aed7b70bab47a04844673bf8d38b771e'
OLD_LABEL = 'steeper than the A1 bank (no category)'
FORMS = {1: 'lone mountain', 2: 'lone mountain/hill country',
         3: 'hill country', 4: 'southern edge of Riftlands turning to plains'}
# Independent transcription of the author's numbered answers against the
# eight previously reviewed counts. Code 2 is one composite terrain class.
RULES = {(16,25): (1,4944), (19,58): (2,1819), (19,59): (2,2801),
         (19,63): (3,1235), (22,53): (3,1812), (35,55): (4,3081),
         (35,65): (3,4744), (43,32): (2,1155)}


def checked_json(path, expected):
    assert digest(path) == expected, path
    return json.loads(path.read_bytes())


def reviewed_masks():
    """Reconstruct each mask from the component fields of its verified review crop."""
    doc = checked_json(LOCATIONS, LOCATIONS_SHA)
    assert doc['table_sha256'] == TABLE_SHA and doc['screen_sha256'] == STEEP_SHA
    result = {}
    for loc in doc['locations']:
        key = tuple(loc['block'])
        code, count = RULES[key]
        path = LOCATIONS.parent/loc['file']
        assert digest(path) == loc['file_sha256']
        by,bx = key
        with np.load(path,allow_pickle=False) as data:
            top,left,bottom,right = data['bbox'].tolist()
            assert [top,left,bottom,right] == loc['bbox']
            y,x = by*BP-top,bx*BP-left
            local = np.s_[y:y+BP, x:x+BP]
            mask = data['dry'][local] & data['ledger_land'][local] & (data['partition_class'][local] == 12)
            for name in ('geology_bits','rough_id','range_id','island_id','named_lake','lake_country','raised'):
                mask &= data[name][local] == 0
            np.testing.assert_array_equal(mask, data['remaining'][local])
            assert mask.shape == (BP,BP) and mask.sum() == loc['cells'] == count
        assert key not in result
        result[key] = mask.astype(np.uint8)*code
    assert result.keys() == RULES.keys()
    return result


def publish(root, out):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BBOX,root=data)
    manifest = verify_inputs()
    table = checked_json(TABLE,TABLE_SHA)
    steep = checked_json(STEEP,STEEP_SHA)
    reviewed = reviewed_masks()
    assert steep['table_sha256'] == TABLE_SHA and steep['remaining_plain_cells'] == 21591
    candidates = {(r['block_y'],r['block_x']):r for r in steep['blocks']}
    assert len(candidates) == 32 and {k for k,r in candidates.items() if r['remaining_plain_cells']} == RULES.keys()

    atlas = LPGeologyMap.load()
    ref = atlas.controls['ruled_terrain_patches']
    asset = checked_json(root/ref['path'],ref['sha256'])
    assert asset['native_cells'] == 21591 and len(asset['blocks']) == len(RULES)
    assert {int(k):v for k,v in asset['codes'].items() if int(k)} == FORMS
    verified = {}
    for block in asset['blocks']:
        key = block['block_y'],block['block_x']
        form,count = RULES[key]
        grid = np.zeros((BP,BP),np.uint8)
        for y,intervals in block['rows']:
            for x0,x1 in intervals:
                assert 0 <= y < BP and 0 <= x0 < x1 <= BP and not grid[y,x0:x1].any()
                grid[y,x0:x1] = block['form_code']
        np.testing.assert_array_equal(grid,reviewed[key])
        assert key not in verified and block['cells'] == count and block['form_code'] == form
        assert block['instance'] == candidates[key]['instance']
        verified[key] = (form,count)
    assert verified == RULES

    sources = Sources(root,data)
    registry,codes,unlocated,hits = registry_blocks(sources)
    for (by,bx),mask in reviewed.items():
        oid = f'OBL-D111-PATCH-{by}-{bx}'
        locator = registry[oid]['locator']
        assert locator['type'] == 'bboxes'
        located = np.zeros((BP,BP),bool)
        y,x = by*BP,bx*BP
        for top,left,bottom,right in locator['yxyx_list']:
            assert y <= top < bottom <= y+BP and x <= left < right <= x+BP
            located[top-y:bottom-y,left-x:right-x] = True
        np.testing.assert_array_equal(located,mask != 0)
    old_sets = table['registry_sets']
    old_codes = table['registry_codes']
    common = set(old_codes) & set(codes)
    grouped = {}
    counts = Counter()
    record = []
    previous_columns = table['columns']
    columns = {k:i for i,k in enumerate(previous_columns)}
    for row in table['rows']:
        key = tuple(row[:2])
        old_ids = {old_codes[i] for i in old_sets[row[columns['registry_set']]]}
        members = tuple(hits[key])
        ids = {codes[i] for i in members}
        assert old_ids & common == ids & common, key
        row[columns['registry_set']] = grouped.setdefault(members,len(grouped))
        patch_ids = {oid for oid in ids if oid.startswith('OBL-D111-PATCH-')}
        assert patch_ids == ({f'OBL-D111-PATCH-{key[0]}-{key[1]}'} if key in RULES else set())
        assert (row[columns['plain_proposal']] == OLD_LABEL) == (key in candidates)
        ruled = []
        if key in candidates:
            before = candidates[key]
            row[columns['plain_proposal']] = None
            n = before['remaining_plain_cells']
            applied = None
            if n:
                applied, total = verified[key]
                assert n == total
                ruled = [[applied,n]]
                counts[applied] += n
            record.append(dict(block_y=key[0],block_x=key[1],instance=before['instance'],
                historical_label=OLD_LABEL,original_eligible_plain_cells=before['original_eligible_plain_cells'],
                open_at_review=n,ruled_form_code=applied,unassigned_review_cells=0,
                disposition='D-111 author ruling' if n else 'Specific earlier terrain covered the eligible ground'))
        row.append(ruled)
    assert counts == {1:4944, 2:5775, 3:7791, 4:3081}
    assert len(record) == 32 and len(table['rows']) == 3907 and len(table['instances']) == 105
    assert {'OBL-D111-PROPULSION','OBL-D111-CARGO-PASSING','OBL-D111-CONNECTOR-HIERARCHY'} <= set(codes)
    assert atlas.controls['navigation']['both_directions'] and atlas.controls['navigation']['authority'] == 'D-111'
    table['columns'] = previous_columns+['ruled_terrain_cells_by_code']
    table.update(registry_codes=codes,registry_sets=list(grouped),unlocated=unlocated,
        authority='D-107 mapped substrates, D-109 water levels and high plains, D-110 outlines and plain transitions, D-111 eight terrain forms and inland passage',
        numeric_controls=atlas.controls,map_provenance=atlas.provenance,prior_table_sha256=TABLE_SHA,
        binding_inputs_sha256=declared.record()['declaration']['binding_inputs_sha256'],
        historical_steep_review=record)
    table['source_sha256'].update(sources.ids)
    table['source_sha256'].update({ref['path']:ref['sha256'],LOCATIONS.relative_to(root).as_posix():LOCATIONS_SHA,
                                   STEEP.relative_to(root).as_posix():STEEP_SHA})
    table['source_sha256'].update(atlas.provenance['numeric_control_sources'])
    table['totals'].update(ruled_terrain_cells_by_code=dict(sorted(counts.items())),ruled_terrain_cells=sum(counts.values()),
                           unassigned_historical_steep_cells=0)
    table['field_evidence'].update(
        ruled_terrain_cells_by_code='Pairs of D-111 form code and exact native-cell count within the original reviewed residual. Codes are listed in the signed ruled_terrain_patches asset. Leave all cells outside it with their applicable controls.',
        historical_steep_review='Retains the original 32 slope flags. Twenty-four had no open plain ground. Eight now have an authored form.',
        numeric_controls='D-109 supplies lake levels, adjoining plain-ring heights and the Saral high-plain target. D-111 navigation supplies the propulsion benchmark, cargo passing and connector hierarchy.')
    dest = out/'BLOCK_BINDINGS.json'
    dest.write_bytes((json.dumps(table,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode())
    summary = dict(registry_sha256=manifest['registry_sha256'],previous_table_sha256=TABLE_SHA,
        block_table_sha256=digest(dest),blocks=len(table['rows']),instances=len(table['instances']),
        historical_steep_blocks=len(record),covered_by_earlier_terrain=24,ruled_blocks=len(verified),
        ruled_native_cells=sum(counts.values()),ruled_native_cells_by_code=dict(sorted(counts.items())),
        forms=FORMS,unassigned_review_cells=0,existing_d110_plain_blend_cells=table['totals']['adjoining_plain_blend_cells'],
        patch_source=ref)
    (out/'TERRAIN_SUMMARY.json').write_bytes((json.dumps(summary,ensure_ascii=False,indent=2)+'\n').encode())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root','work','out'):
        parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        publish(args.root,args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
