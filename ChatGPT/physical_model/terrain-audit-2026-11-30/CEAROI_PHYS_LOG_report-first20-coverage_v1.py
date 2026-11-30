"""Bind twenty complete manual report readings and recheck exact bytes."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    capture = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/reports_r1/out/CEAROI_PHYS_LOG_report-document-capture_v1.json')
    raw = capture.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == '58331600a8364843e0001d568bbdb3bba4b0f00bfa682b1d6396d1ddb3869af7'
    frozen = json.loads(raw)
    records = []
    for row in frozen['records'][:20]:
        actual = Path(row['path']).read_bytes()
        original = Path(row['retained_original']).read_bytes()
        assert actual == original
        assert hashlib.sha256(actual).hexdigest() == row['sha256']
        assert len(actual) == row['bytes']
        records.append(dict(row, semantic_state='COMPLETE_DOCUMENT_BODY_READ',
                            evidence='CEAROI_PHYS_LOG_report-first20-source-evidence_v1.md',
                            primary_linked_receipts_newly_verified=False))
    result = dict(records=records, complete_body_identities=20, fresh_hash_matches=20,
                  source_bytes=sum(row['bytes'] for row in records),
                  complete_reading_packets=list(range(7)),
                  incomplete_document_in_last_packet=20,
                  selected_report_identities=366, broader_report_semantics_complete=False,
                  audited_execution=0, world_cells_read=0, terrain_generated=False)
    (a.out / 'CEAROI_PHYS_LOG_report-first20-coverage_v1.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
