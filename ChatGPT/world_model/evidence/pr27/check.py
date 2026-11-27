"""Read the P9 registry union back through the place and routing interfaces."""
import argparse
import csv
import json
import os
from pathlib import Path

import numpy as np
from world_model.lp_basin_routes import resolve_basin_routes
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, UNCARRIED
from world_model.safe_io import resolve_asset
from register import BASE, HERE, P9, PLACES, REG, REVIEW, ROOT, RULE, SEARCH, digest, read


def run(out):
    data = Path(os.environ['CEAROI_ROOT'])
    candidate = read(SEARCH)
    box = candidate['native_bbox']
    declared.require_inside('lp', box, root=data)
    gate = declared.record()
    manifest_path = HERE/'BINDING_INPUTS.json'
    manifest = read(manifest_path)
    assert digest(manifest_path) == gate['declaration']['binding_inputs_sha256']
    assert digest(REG) == gate['registry_sha256'] == manifest['registry_sha256']
    assert manifest['prior_manifest_sha256'] == digest(BASE/'BINDING_INPUTS.json')
    for path, expected in {**manifest['files'], **candidate['inputs']}.items():
        assert digest(ROOT/path) == expected, path
    registry = Registry(str(data), str(REG))
    rows = {r['obligation_id']: r for r in registry.rows if r['status'] == 'CURRENT' and 'lp' in r['sheets']}
    routing = resolve_basin_routes(registry.rows)[candidate['basin']]
    assert routing['checked_native_candidate'] == rows[P9]['routing']['checked_native_candidate']
    assert routing['checked_native_candidate']['sha256'] == digest(SEARCH)
    assert routing['corridor_status'] == 'unresolved' and routing['legs'][0]['direction'] == 'E'
    members = rows[P9]['locator']['locators']
    assert members[:-1] == [dict(type='npz_label',path='v3_new_world/modeling/intermediates/rf1/'
        'basin_inventory2_20261004_w1_lp/lp_depression_labels.npz',key='labels',values=[11543]),
        dict(type='bbox',yxyx=[6549,3453,6550,3454])]
    assert members[-1] == candidate['locator']
    # The registry bitset has 8192 columns. Restrict the physical readback to the declared crop.
    def mask_window(locator):
        y, x, y1, x1 = box
        packed = registry._packed_locator(locator)[y:y1, x//8:(x1+7)//8]
        return np.unpackbits(packed, axis=1)[:,x%8:x%8+x1-x].astype(bool)
    original = mask_window(dict(type='any_of', locators=members[:-1]))
    current = mask_window(rows[P9]['locator'])
    indexed = mask_window(members[-1])
    assert indexed.sum() == candidate['native_cells']
    for which in ('0f','1f'):
        journal = HERE.parent/'pi27/build_r3/out'/which/'journal'
        commit = read(journal/'commit-000001.json')
        assert commit['state']['native_bbox'] == box
        with np.load(resolve_asset(journal,commit['blob']['path']),allow_pickle=False) as blob:
            np.testing.assert_array_equal(indexed, np.isfinite(blob['surface_m']))
            assert np.count_nonzero(indexed & blob['source_basin']) == candidate['source_basin_cells_in_surface']
            assert np.count_nonzero(~indexed & blob['source_basin']) == candidate['mountain_source_cells_outside']
    np.testing.assert_array_equal(current, indexed | original)
    added = np.argwhere(current & ~original)
    y, x = map(int, added[len(added)//2] + box[:2])
    assert P9 in {h['obligation_id'] for h in registry.check(dict(bbox=[y,x,y+1,x+1]))['hits']}
    places = read(PLACES)['blocks']
    row = rows[REVIEW]
    assert row['author_verbatim'] == 'Review blocks individually' and row['carrier'] == 'STANDING_RULE'
    assert RULE.read_text(encoding='utf-8').splitlines()[row['source_line']-1] == '> ' + row['author_verbatim']
    assert sorted(row['locator']['yxyx_list']) == sorted(item['box'] for item in places)
    assert len({tuple(item['block_yx']) for item in places}) == len(places) == 225
    assert manifest['individual_plain_review']['block_assignments_approved_by_D114'] == 0
    with REG.with_suffix('.csv').open(encoding='utf-8',newline='') as stream:
        projected = {r['obligation_id']:r for r in csv.DictReader(stream)}
    assert projected[REVIEW]['decision'] == row['decision'] and projected[P9]['carrier_evidence'] == rows[P9]['carrier_evidence']
    assert manifest['level_plain_scalar_profile'] == read(BASE/'BINDING_INPUTS.json')['level_plain_scalar_profile']
    # Use each whole proposed block, including the guarded margin around its screened plain square.
    unmarked = [item for item in places if item['status'] == 'unmarked_plain_window']
    overlaps = []
    for item in places:
        a,b,c,d = item['box']
        u,v = max(a,box[0]), max(b,box[1])
        w,z = min(c,box[2]), min(d,box[3])
        if u<w and v<z:
            count = int(indexed[u-box[0]:w-box[0],v-box[1]:z-box[1]].sum())
            if count:
                overlaps.append(dict(instance=item['instance'],block_yx=item['block_yx'], native_cells=count,status=item['status']))
    unmarked_hits = [r for r in overlaps if r['status']=='unmarked_plain_window']
    carry = read(HERE/'CARRY_OVER_LP.json')
    assert carry['rows'] == read(BASE/'CARRY_OVER_LP.json')['rows']
    assert {item['obligation_id'] for item in carry['rows']} == {k for k,r in rows.items() if r['carrier'] in UNCARRIED}
    result = dict(status='PASS', registry_sha256=digest(REG), manifest_sha256=digest(manifest_path),
        p9_native_trial_cells=candidate['native_cells'], p9_cells_new_to_lookup=len(added), p9_new_lookup_witness_yx=[y,x],
        native_basin_cells=candidate['source_basin_cells'], native_basin_cells_with_hill_valley=candidate['source_basin_cells_in_surface'],
        mountain_source_cells_outside=candidate['mountain_source_cells_outside'], author_review_answer=row['author_verbatim'],
        block_review_items=len(places), d114_approved_assignments=0, original_unmarked_blocks=len(unmarked),
        p9_overlaps_with_previously_unmarked_blocks=len(unmarked_hits), all_proposed_block_overlaps=overlaps,
        current_unmarked_blocks=len(unmarked)-len(unmarked_hits),
        current_blocks_requiring_cell_level_review=len(places)-len(unmarked)+len(unmarked_hits),
        prior_lp_controls_carried=len(carry['rows']))
    out.mkdir(exist_ok=True,parents=True)
    (out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root','out','work'):
        parser.add_argument('--'+key, type=Path, required=True)
    run(parser.parse_args().out)
