"""Verify D-115 at every reviewed address against the signed native masks and actual registry lookup."""
import argparse
import csv
from collections import Counter
import json
import os
from pathlib import Path
import subprocess

import numpy as np
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, SHAPE, UNCARRIED, parse_place
from register import ACCEPTED, DECISION_ID, HERE, MASK, PREVIOUS_ID, PRIOR, REGISTRY, ROOT, RULING, WORDS, digest, read, relative, save


def check(out):
    data_root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,*SHAPE],root=data_root)
    gate = declared.record()
    manifest = read(HERE/'BINDING_INPUTS.json')
    assert manifest['registry_sha256'] == digest(REGISTRY) == gate['registry_sha256']
    assert digest(HERE/'BINDING_INPUTS.json') == gate['declaration']['binding_inputs_sha256']
    for name,expected in manifest['files'].items():
        assert digest(ROOT/name) == expected, name
    prior_path = relative(REGISTRY)
    base = json.loads(subprocess.check_output(['git','show','9bde02487:'+prior_path],cwd=ROOT))
    previous = {row['obligation_id']:row for row in base['obligations']}
    registry = Registry(str(data_root),str(REGISTRY))
    current = {row['obligation_id']:row for row in registry.rows}
    assert set(current) == set(previous) | {DECISION_ID}
    assert all(current[k] == row for k,row in previous.items() if k != PREVIOUS_ID)
    older = current[PREVIOUS_ID]
    assert {k for k in older if older[k] != previous[PREVIOUS_ID][k]} == {'status','status_reason','amended_by'}
    assert older['amended_by'] == 'D-115' and older['author_verbatim'] == 'Review blocks individually'
    row = current[DECISION_ID]
    assert row['status'] == 'CURRENT' and row['author_verbatim'] == WORDS
    assert RULING.read_text(encoding='utf-8').splitlines()[row['source_line']-1] == '> '+WORDS
    with REGISTRY.with_suffix('.csv').open(encoding='utf-8',newline='') as source:
        csv_rows = list(csv.DictReader(source))
    assert {r['obligation_id'] for r in csv_rows} == set(current)
    for item in csv_rows:
        record = current[item['obligation_id']]
        projected = dict(record, sheets=' '.join(record['sheets']), values='; '.join(map(str,record['values'])),
                         has_locator=bool(record['locator']))
        assert all(value == ('' if projected[key] is None else str(projected[key])) for key,value in item.items())

    decisions = read(ACCEPTED)
    binding = manifest['individual_plain_review']
    assert binding['acceptance_obligation_id'] == DECISION_ID and binding['accepted_inventory_sha256'] == digest(ACCEPTED)
    assert binding['mask_sha256'] == digest(MASK)
    locator = registry.locator_mask(row['locator'])
    total_area = 0
    summaries = Counter()
    witnesses = {}
    with np.load(MASK,allow_pickle=False) as z:
        tiles = dict(zip(map(tuple,z['block_yx']),z['cells'],strict=True))
    assert len(tiles) == len(decisions['blocks']) == 225
    for block in decisions['blocks']:
        y,x,y1,x1 = block['bbox_yx']
        mask = tiles.pop((block['row'],block['col']))
        assert mask.shape == (y1-y,x1-x) and locator[y:y1,x:x1].all()
        assert np.count_nonzero(mask==1) == block['ordinary_cells']
        assert np.count_nonzero(mask>1) == block['excluded_plain_cells']
        expected = 'governed' if block['ordinary_cells']==0 else 'mixed' if block['excluded_plain_cells'] else 'ordinary'
        assert expected == block['treatment']
        summaries[expected] += 1
        total_area += mask.size
        witnesses.setdefault(expected,(block['id'],(y+y1)//2,(x+x1)//2))
    assert not tiles and np.count_nonzero(locator) == total_area
    assert dict(summaries) == decisions['summary']['blocks_by_treatment']
    assert manifest['level_plain_scalar_profile'] == read(PRIOR/'BINDING_INPUTS.json')['level_plain_scalar_profile']
    by_witness = {}
    for kind,(block,y,x) in witnesses.items():
        spec,_ = parse_place(registry,f'{y},{x}')
        matching = {h['obligation_id']:h for h in registry.check(spec)['hits']}
        assert matching[DECISION_ID]['share_of_region'] == 1 and matching[DECISION_ID]['author_verbatim'] == WORDS
        assert PREVIOUS_ID not in matching and 'OBL-D113-LEVEL-PLAIN-SCALARS' in matching
        by_witness[kind] = dict(block=block,native_yx=[y,x],d115_share=matching[DECISION_ID]['share_of_region'])
    carry = read(HERE/'CARRY_OVER_LP.json')
    assert carry['rows'] == read(PRIOR/'CARRY_OVER_LP.json')['rows']
    assert {r['obligation_id'] for r in carry['rows']} == {k for k,r in current.items()
        if r['status']=='CURRENT' and 'lp' in r['sheets'] and r['carrier'] in UNCARRIED}
    out.mkdir(exist_ok=True,parents=True)
    save(out/'CHECK.json',dict(status='PASS',registry_sha256=digest(REGISTRY),author_words=WORDS,
         accepted_sha256=digest(ACCEPTED), accepted_blocks=len(decisions['blocks']), receipts=decisions['summary'],
         unique_box_cells=total_area, registry_lookup_witnesses=by_witness,
         separate_lp_controls_carried=len(carry['rows']), prior_unrelated_rows_verified=len(previous)-1,
         projected_csv_rows=len(csv_rows)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_ = parser.parse_known_args()
    check(args.out)
