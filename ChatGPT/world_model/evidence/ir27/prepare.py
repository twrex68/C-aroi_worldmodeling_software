"""Retain the verified LP controls for individual read-only review of eight plain patches."""
import json
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/'pc27'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prepare():
    declaration = json.loads((PREVIOUS/'OBLIGATIONS.json').read_bytes())
    table = PREVIOUS/'current_r1/out/BLOCK_BINDINGS.json'
    review = PREVIOUS/'steep_r1/out/STEEP_REVIEW.json'
    screened = json.loads(review.read_bytes())
    assert screened['table_sha256'] == digest(table)
    assert screened['with_remaining_ground'] == 8 and screened['remaining_plain_cells'] == 21591
    declaration.update(scope='Individual review of the eight surviving steep plain candidates, 27 November 2026',
                       source_block_table_sha256=digest(table), source_steep_review_sha256=digest(review))
    for entry in declaration['accept']:
        entry['authority'] = 'Author, 27 November 2026: Review the eight locations individually'
        entry['reason'] = 'Individual location review using the existing control. '+entry['reason']
    (HERE/'OBLIGATIONS.json').write_bytes((json.dumps(declaration,ensure_ascii=False,indent=1)+'\n').encode())


if __name__ == '__main__':
    prepare()
