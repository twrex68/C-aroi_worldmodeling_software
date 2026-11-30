"""Bind two read reviewer clients and one recovered dependency test generator."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    scope = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/othercode_r1/out/CEAROI_PHYS_LOG_nonpython-source-scope_v1.json')
    doc = json.loads(scope.read_text(encoding='utf-8'))
    assert len(doc['selected']) == 3
    main_root = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding')
    roles = {
        '118307922bfb8262e59c2cf1cb3c64aad9b006ff25b8f66fb87d4246fb1a5f5b':
            'Actual browser editor with debounced per-ID revision-aware POSTs, server receipts, local pending backup, conflict handling and bulk export/import; backend transaction behavior is separate.',
        'b077a06a86b44decd8ebd8a156ea89a7c73df5103d59e08bbd857bdad25ffc73':
            'Plain-treatment suggestions from published eligible/excluded counts, water/terrain roles, neighboring proposals and spherical center distance; proposals explicitly do not assign world terrain.',
        '758118b72f957fbe62089d770a33f94100b4f7af334f60d867af32969112c05b':
            'R dependency-test data generator: fourteen contingency tables, two confidence levels, three alternatives, fisher.test results serialized to a Python fixture; no terrain computation.',
    }
    records = []
    for row in doc['selected']:
        path = Path(row['path']) if row['path'] else main_root / row['aliases'][0].split(':', 1)[1]
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256']
        if row['bytes'] is not None:
            assert len(raw) == row['bytes']
        target = a.out / ('CEAROI_PHYS_LOG_other-code-original-' + row['sha256'] + '_v1.txt')
        target.write_bytes(raw)
        records.append(dict(row, path=str(path), bytes=len(raw), retained_original=str(target),
                            state='COMPLETE_LITERAL_BODY_READ', actual_role=roles[row['sha256']],
                            evidence='CEAROI_PHYS_LOG_nonpython-source-evidence_v1.md',
                            availability='Escalated read recovered exact R alias; prior null metadata preserved in frozen scope.' if row['path'] is None else 'Fresh exact source match',
                            target_execution='NOT_EXECUTED_BY_AUDIT'))
    (a.out / 'CEAROI_PHYS_LOG_nonpython-source-coverage_v1.json').write_text(
        json.dumps(dict(records=records, identities=3, target_imports=0, target_executions=0,
                        world_cells_read=0, patch_applications=0, phase_a_complete=False), indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
