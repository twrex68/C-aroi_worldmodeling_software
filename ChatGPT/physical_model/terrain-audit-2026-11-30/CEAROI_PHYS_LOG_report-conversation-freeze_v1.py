"""Freeze only assigned documentary REPORT032-139; stdlib custody, no models."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).parent
CAPTURE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/reports_r1/out/CEAROI_PHYS_LOG_report-document-capture_v1.json')
EXPECTED = '58331600a8364843e0001d568bbdb3bba4b0f00bfa682b1d6396d1ddb3869af7'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    assert sha(CAPTURE.read_bytes()) == EXPECTED
    capture = json.loads(CAPTURE.read_text(encoding='utf-8'))
    selected = [r for r in capture['records'] if 32 <= r['number'] <= 139]
    assert len(selected) == 108 and len({r['sha256'] for r in selected}) == 108
    records = []
    for row in selected:
        original = Path(row['path']).read_bytes()
        retained = Path(row['retained_original']).read_bytes()
        assert original == retained and len(original) == row['bytes'] and sha(original) == row['sha256']
        assert not row['credential_url_redactions']
        records.append(dict(row, fresh_source_and_retained_exact=True, semantic_state='FROZEN_PENDING_COMPLETE_BODY_READING'))
    result = dict(scope='FINITE_REPORT_DOCUMENTS032_139_INCLUSIVE', count=108,
                  source_bytes=sum(r['bytes'] for r in records), capture=str(CAPTURE),
                  capture_sha256=EXPECTED, records=records,
                  linked_arrays_opened=False, model_targets_imported=False,
                  model_targets_executed=False, source_or_canon_modified=False)
    out = HERE / 'CEAROI_PHYS_LOG_report-conversation-roster_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=108, source_bytes=result['source_bytes'], roster_sha256=sha(out.read_bytes()),
                          max_document_bytes=max(r['bytes'] for r in records), roster_bytes=out.stat().st_size)))


if __name__ == '__main__':
    main()
