"""Register the author's acceptance of the signed individual LP plain proposals."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
PRIOR = HERE.parent / 'pr27'
REGISTRY = MODEL / 'obligations/REGISTRY.json'
RULING = HERE / 'RULING.md'
ACCEPTED = HERE.parent / 'pa27/accept_r1/out/ACCEPTED.json'
GEOGRAPHY = HERE.parent / 'bi27/blocks_r2/out/BLOCK_REVIEW.json'
MASK = GEOGRAPHY.with_name('BLOCK_MASKS.npz')
PREVIOUS_ID = 'OBL-D114-LEVEL-PLAIN-BLOCK-REVIEW'
DECISION_ID = 'OBL-D115-LEVEL-PLAIN-BLOCK-ACCEPTANCE'
WORDS = 'all proposals accepted on review.'
sys.path.insert(0, str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def relative(path):
    return path.relative_to(ROOT).as_posix()


def save(path, value):
    data = (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
    if path.exists():
        if path.read_bytes() != data:
            raise ValueError(f'Existing record differs at {path}')
    else:
        path.write_bytes(data)


def register(out):
    prior_manifest = PRIOR / 'BINDING_INPUTS.json'
    assert digest(prior_manifest) == '1e7f9bf0404de79eadbec7033a8222dbe5e444bcdd23cd5f6af2e2cbbb483497'
    prior = read(prior_manifest)
    assert digest(ACCEPTED) == '69c4b3ec280b398c213b1947f9a9d0671ea527b57b886133caac287b251327cd'
    accepted = read(ACCEPTED)
    assert accepted['user_words'] == WORDS and accepted['decision'] == 'D-115'
    assert accepted['source_mask_sha256'] == digest(MASK)
    geography = read(GEOGRAPHY)
    assert digest(GEOGRAPHY) == 'f652536700b9136df141fb60881fbb7bb289f3039db7cd22b5bc00774df67408'
    assert geography['registry_sha256'] == prior['registry_sha256']
    records = {row['id']: row for row in geography['blocks']}
    blocks = accepted['blocks']
    assert len(blocks) == len(records) == 225 and {r['id'] for r in blocks} == set(records)
    assert len({r['district'] for r in blocks}) == 16
    for block in blocks:
        assert block['accepted_text'] and block['decision_status'] == 'accepted' and block['authority'] == 'D-115'
        source = records[block['id']]
        for key in ('bbox_yx','row','col','district','ordinary_cells','excluded_plain_cells','exclusions'):
            assert block[key] == source[key], (block['id'],key)
    summary = accepted['summary']
    assert summary['ordinary_cells'] == sum(r['ordinary_cells'] for r in blocks) == 1559200
    assert summary['excluded_plain_cells'] == sum(r['excluded_plain_cells'] for r in blocks) == 232260
    assert sum(r['ordinary_cells']==0 for r in blocks) == 21
    assert sum(r['prior_draft'] is not None for r in blocks) == summary['prior_drafts'] == 7
    locator = dict(type='bboxes', yxyx_list=[r['bbox_yx'] for r in blocks],
                   note='Reviewed block extents. Use the accepted proposals and native eligibility flags inside each block.')
    line = RULING.read_text(encoding='utf-8').splitlines().index('> ' + WORDS) + 1
    row = dict(obligation_id=DECISION_ID, source_id='D-115', date='2026-11-27', sheets=['lp'],
               place='225 individually reviewed LP level-plain blocks in 16 districts',
               decision=f'Author: "{WORDS}" Apply each listed local treatment and the D-113 texture on its eligible ordinary plain. '
                        'Preserve its terrain, waterways, and detailed transitions. The 21 fully governed blocks retain their existing terrain.',
               values=['225 accepted individual proposals', '1,559,200 eligible plain cells',
                       '232,260 reserved plain cells', '21 accepted treatments with zero eligible cells'],
               source_file=relative(RULING), source_line=line, author_verbatim=WORDS, status='CURRENT',
               status_reason='Concludes the D-114 review for these 225 blocks. Existing specific terrain and water rulings remain in force.',
               amended_by=None, carrier='STANDING_RULE',
               carrier_evidence=relative(ACCEPTED) + ' with the exact accepted text, prior saved drafts and signed eligible-cell masks.',
               locator=locator, named_artifacts=list(map(relative,[ACCEPTED,MASK,GEOGRAPHY,RULING])),
               cited_in_governing=['D-109','D-110','D-111','D-112','D-113','D-114','D-115'])
    doc = read(REGISTRY)
    active = {r['obligation_id']: r for r in doc['obligations']}
    old = active[PREVIOUS_ID]
    assert sorted(old['locator']['yxyx_list']) == sorted(locator['yxyx_list'])
    if DECISION_ID not in active:
        assert digest(REGISTRY) == prior['registry_sha256'] and old['status'] == 'CURRENT'
        old.update(status='SUPERSEDED', status_reason='D-115 completes individual review for all 225 block proposals.',
                   amended_by='D-115')
        doc['obligations'].append(row)
    else:
        assert active[DECISION_ID] == row
        assert old['status'] == 'SUPERSEDED' and old['amended_by'] == 'D-115'
    write_registry(doc)
    with REGISTRY.with_suffix('.csv').open(encoding='utf-8',newline='') as stream:
        csv_rows = {item['obligation_id']: item for item in csv.DictReader(stream)}
    assert csv_rows[DECISION_ID]['decision'] == row['decision'] and WORDS in csv_rows[DECISION_ID]['decision']
    prior_carry = PRIOR / 'CARRY_OVER_LP.json'
    assert digest(prior_carry) == prior['files'][relative(prior_carry)]
    carry = HERE / 'CARRY_OVER_LP.json'
    old_carry = read(prior_carry)
    save(carry, dict(old_carry, registry_sha256=digest(REGISTRY), prior_inventory_sha256=digest(prior_carry),
                     prior_rows_retained=len(old_carry['rows'])))
    files = dict(prior['files'])
    for path in (RULING, ACCEPTED, GEOGRAPHY, MASK, carry):
        files[relative(path)] = digest(path)
    manifest = HERE / 'BINDING_INPUTS.json'
    review = dict(prior['individual_plain_review'], acceptance_obligation_id=DECISION_ID,
                  accepted_inventory=relative(ACCEPTED), accepted_inventory_sha256=digest(ACCEPTED),
                  mask=relative(MASK), mask_sha256=digest(MASK), accepted_by_D115=summary)
    save(manifest, dict(prior, registry_sha256=digest(REGISTRY), prior_manifest_sha256=digest(prior_manifest),
                        files=files, individual_plain_review=review))
    declaration = read(HERE.parent/'bi27/OBLIGATIONS.json')
    declaration.update(binding_inputs_sha256=digest(manifest),
                       scope='Read back the D-115 registry and signed eligibility inside all 225 reviewed blocks. '
                             'The specific terrain and waterway protections are those checked for these same blocks under D-114.')
    save(HERE/'OBLIGATIONS_READBACK.json',declaration)
    out.mkdir(parents=True,exist_ok=True)
    save(out/'REGISTERED.json',dict(registry_sha256=digest(REGISTRY),binding_inputs_sha256=digest(manifest),
         accepted_sha256=digest(ACCEPTED), csv_sha256=digest(REGISTRY.with_suffix('.csv')), decision_id=DECISION_ID))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    args,_=parser.parse_known_args()
    register(args.out)
