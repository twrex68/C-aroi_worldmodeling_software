"""Bind three manually read linked payloads without applying or executing them."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


ROLES = [
    'Pinned medium-chain v34 host-restart recovery patch; receipt, event, retry and remaining-wall guards, not new terrain equations.',
    'Historical v11 procedural plateau, antecedent trunk and spatial process-control construction.',
    'Historical v13 procedural meander/plateau refinement and material/control fields; bounded retry can return an unqualified last course.',
]


def main(a):
    assert declared.record()['declaration']['no_world_region']
    capture = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/payload_r1/out/CEAROI_PHYS_LOG_linked-payload-capture_v1.json')
    source = json.loads(capture.read_text(encoding='utf-8'))
    assert len(source['records']) == len(ROLES) == 3
    records = []
    for row, role in zip(source['records'], ROLES):
        actual = Path(row['path']).read_bytes()
        retained = Path(row['capture']).read_bytes()
        assert actual == retained
        assert len(actual) == row['bytes']
        assert hashlib.sha256(actual).hexdigest() == row['sha256']
        records.append(dict(row, state='COMPLETE_LITERAL_BODY_READ', actual_role=role,
                            evidence='CEAROI_PHYS_LOG_linked-payload-source-evidence_v1.md',
                            historical_runtime='NOT_ESTABLISHED_BY_SOURCE_READING',
                            current_adoption='NOT_ADOPTED_BY_THIS_AUDIT'))
    result = dict(records=records, identities=3, fresh_hash_matches=3,
                  source_bytes=sum(row['bytes'] for row in records),
                  semantic_reading_complete=True, target_imports=0, target_executions=0,
                  patch_applications=0, world_cells_read=0,
                  inventory_extension_limit='Explicit linked patch/txt payloads; not a claim that the Python-source selector includes them.',
                  missing_temp_base=source['temp_base'], all_project_source_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_linked-payload-source-coverage_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
