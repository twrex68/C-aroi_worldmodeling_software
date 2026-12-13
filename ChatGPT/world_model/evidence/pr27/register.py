"""Add the verified P9 candidate and record individual review of the level-plain proposals."""
from copy import deepcopy
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
ROOT = MODEL.parents[1]
BASE = HERE.parent / 'lp27'
REG = MODEL / 'obligations/REGISTRY.json'
PLACES = HERE.parent / 'ls27/places_r1/out/PLACES.json'
SEARCH = HERE / 'export_r1/out/P9_LOCATOR.json'
RULE = HERE / 'RULING.md'
REVIEW = 'OBL-D114-LEVEL-PLAIN-BLOCK-REVIEW'
P9 = 'OBL-R127-1-P9'
sys.path.insert(0, str(ROOT/'ChatGPT/terrain_registry_review_20261125/checks'))
from record_lp_routes import write_registry
from hashlib import sha256


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes().decode('utf-8-sig'))


def save(path, payload):
    data = (json.dumps(payload, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f'Existing record differs at {path}')
    if not path.exists():
        path.write_bytes(data)


def relative(path):
    return path.relative_to(ROOT).as_posix()


def main():
    prior = read(BASE/'BINDING_INPUTS.json')
    assert digest(BASE/'BINDING_INPUTS.json') == 'dfb9c1f89bacffe4510bf175e8e1394c1d472486f3e4a21ddbd3644fb19b11df'
    assert digest(PLACES) == '8701c1cf4ffac2c3cc6f86b5da231ecc24690c4cf6cae214cd6c34a0e47cd571'
    places = read(PLACES)
    assert places['registry_sha256'] == prior['registry_sha256']
    blocks = places['blocks']
    assert len({(r['instance'], *r['block_yx']) for r in blocks}) == len(blocks) == 225
    proposal_locator = dict(type='bboxes',yxyx_list=[r['box'] for r in blocks],
                            note='The 225 proposed map blocks requiring individual review. '
                                 'A box identifies a review item. Terrain and water features keep their own controls.')
    text = RULE.read_text(encoding='utf-8').splitlines()
    words = 'Review blocks individually'
    line = text.index('> ' + words) + 1
    decision = dict(obligation_id=REVIEW, source_id='D-114', date='2026-11-27', sheets=['lp'],
                    place='The 225 proposed level interior plain blocks on LP, by district, native row and column',
                    decision='Review each proposed level-plain block individually before assigning the texture to '
                             'its ordinary plain. D-114 approves zero assignments.',
                    values=['225 individual review items', '0 terrain assignments approved by D-114'],
                    source_file=relative(RULE), source_line=line, author_verbatim=words, status='CURRENT',
                    status_reason='The proposed blanket assignment was not selected. D-113 governs class texture '
                                  'and gives no placement authority. Existing watercourse and terrain controls apply.',
                    amended_by=None, carrier='STANDING_RULE',
                    carrier_evidence='The proposals retain individual district and block IDs. Read each subsequent '
                                     'author ruling by block before dispatch.',
                    locator=proposal_locator, named_artifacts=[relative(PLACES),relative(RULE)],
                    cited_in_governing=['D-113','D-114'])
    case = read(SEARCH)
    assert case['obligation_id'] == P9 and case['native_cells'] == 2232
    for name, expected in case['inputs'].items():
        assert digest(ROOT/name) == expected, name
    doc = read(REG)
    rows = {row['obligation_id']: row for row in doc['obligations']}
    already = REVIEW in rows
    if already:
        assert rows[REVIEW] == decision
    else:
        assert digest(REG) == prior['registry_sha256']
    row = deepcopy(rows[P9])
    assert row['routing']['corridor_status'] == 'unresolved'
    assert row['routing']['legs'][0]['ledger_point_yx'] == case['ruled_east_shore_witness_yx']
    locators = row['locator']['locators']
    assert locators[0]['values'] == [11543] and locators[1]['type'] == 'bbox'
    if not already:
        assert len(locators) == 2
        locators.append(case['locator'])
    else:
        assert locators[2:] == [case['locator']]
    row['routing']['checked_native_candidate'] = dict(
        path=relative(SEARCH), sha256=digest(SEARCH), cells=case['native_cells'],
        meaning='Common native grade in both isthmus trials, including 274 eligible source basin cells. '
                'The eastward shore destination is authored. Mountain source terrain and 50 m routing remain open.')
    row['routing']['coverage'] = 'Source basin, shore witness and native P9 engineering candidate.'
    row['carrier_evidence'] = ('October routing ledger, native basin label 11543 and independently verified native '
                               'isthmus candidate. Physical routing over the remaining 704 mountain source cells is open.')
    if relative(SEARCH) not in row['named_artifacts']:
        row['named_artifacts'].append(relative(SEARCH))
    if already:
        assert rows[P9] == row
    else:
        rows[P9] = row
        rows[REVIEW] = decision
        doc['obligations'] = list(rows.values())
        write_registry(doc)
    previous_carry = read(BASE/'CARRY_OVER_LP.json')
    assert prior['files'][relative(BASE/'CARRY_OVER_LP.json')] == digest(BASE/'CARRY_OVER_LP.json')
    carry = HERE/'CARRY_OVER_LP.json'
    save(carry, dict(previous_carry, registry_sha256=digest(REG), prior_inventory_sha256=digest(BASE/'CARRY_OVER_LP.json'),
                     prior_rows_retained=len(previous_carry['rows'])))
    files = dict(prior['files'])
    for path in (RULE, SEARCH, PLACES, carry, HERE.parent/'pi27/read_r2/out/READBACK.json', HERE.parent/'pi27/build_r3/out/BUILD.json'):
        files[relative(path)] = digest(path)
    manifest = HERE/'BINDING_INPUTS.json'
    proposed = dict(prior, registry_sha256=digest(REG), prior_manifest_sha256=digest(BASE/'BINDING_INPUTS.json'),
                    physical_native_candidates=[*prior['physical_native_candidates'],'P9'], files=files,
                    individual_plain_review=dict(obligation_id=REVIEW, proposal_inventory=relative(PLACES), blocks=225,
                                                 block_assignments_approved_by_D114=0))
    save(manifest, proposed)
    declaration = read(HERE/'OBLIGATIONS.json')
    declaration.update(binding_inputs_sha256=digest(manifest), scope='Check that geographic lookup and the basin '
                       'routing entry point carry the P9 native candidate. Check saved level-plain block addresses '
                       'against that footprint and the individual-review rule.')
    save(HERE/'OBLIGATIONS_READBACK.json', declaration)
    with REG.with_suffix('.csv').open(encoding='utf-8',newline='') as stream:
        projected = {item['obligation_id']:item for item in csv.DictReader(stream)}
    assert projected[REVIEW]['decision'] == decision['decision'] and projected[P9]['carrier_evidence'] == row['carrier_evidence']
    print('Registered', REVIEW, 'and P9. Registry', digest(REG), 'manifest', digest(manifest))


if __name__ == '__main__':
    main()
