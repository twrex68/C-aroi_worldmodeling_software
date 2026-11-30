"""Reconcile complete contextual readings to the fixed original REPORT capture."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    capture_path = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/reports_r1/out/CEAROI_PHYS_LOG_report-document-capture_v1.json')
    raw = capture_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '58331600a8364843e0001d568bbdb3bba4b0f00bfa682b1d6396d1ddb3869af7'
    capture = json.loads(raw)
    maps = [audit / ('CEAROI_PHYS_LOG_' + name) for name in (
        'report-first20-coverage_v1.json', 'report-next5-coverage_v1.json',
        'report-next7-coverage_v1.json', 'report-conversation-source-coverage_v1.json',
        'report-process-semantic-coverage_v1.json', 'report-lineage-semantic-coverage_v1.json')]
    records = []
    map_identities = []
    for path in maps:
        payload = path.read_bytes()
        doc = json.loads(payload)
        batch = doc['records']
        for record in batch:
            state = record.get('semantic_review', record.get('semantic_state'))
            assert state in {'COMPLETE_DOCUMENT_BODY_READ', 'COMPLETE_CONTEXTUAL_DOCUMENT_BODY_READ',
                             'COMPLETE_CONTEXTUAL_BODY_READ'}, (path, state)
        records.extend(batch)
        map_identities.append(dict(path=str(path), sha256=hashlib.sha256(payload).hexdigest(),
                                   records=len(batch)))
    assert len(records) == 366
    by_sha = {r['sha256']: r for r in records}
    assert len(by_sha) == 366
    originals = capture['records']
    assert len(originals) == 366 and set(by_sha) == {r['sha256'] for r in originals}
    for row in originals:
        observed = by_sha[row['sha256']]
        assert int(observed['bytes']) == int(row['bytes'])
    result = dict(capture=dict(path=str(capture_path), sha256=hashlib.sha256(raw).hexdigest()),
                  maps=map_identities, identities=366,
                  original_bytes=sum(int(r['bytes']) for r in records),
                  semantic_basis='Complete contextual reading by assigned readers, substantive notes reviewed by root.',
                  role='Historical documentary evidence, not current instructions or automatically verified linked payloads.',
                  records=records, source_code_promotions=0, target_imports=0,
                  target_executions=0, world_cells_read=0, phase_a_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_report-coverage-union_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=366, original_bytes=result['original_bytes'], source_code_promotions=0)))


if __name__ == '__main__':
    dispatch(main)
