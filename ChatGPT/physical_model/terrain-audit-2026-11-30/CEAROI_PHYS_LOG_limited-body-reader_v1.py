"""Capture all59 limited-proof identities for explicit full literal source review."""
import csv
import difflib
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    shared = Path(__file__).parent / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['semantic_review'] == 'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW']
    assert len(rows) == 59
    originals = []
    for row in rows:
        raw = Path(row['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256']
        target = a.out / ('CEAROI_PHYS_LOG_limited-original-' + row['sha256'] + '_v1.txt')
        target.write_bytes(raw)
        originals.append(dict(row, bytes=len(raw), retained_original=str(target)))
    known = {}
    sections = []
    records = []
    for row in sorted(originals, key=lambda r: (r['bytes'], r['sha256'])):
        text = Path(row['retained_original']).read_text(encoding='utf-8-sig').replace('\r\r\n', '\n').replace('\r\n', '\n')
        lines = text.splitlines(True)
        choices = [(len(text), '', text)]
        for sha, prior in known.items():
            delta = ''.join(difflib.unified_diff(prior, lines, fromfile=sha, tofile=row['sha256'], n=3))
            choices.append((len(delta), sha, delta))
        _, base, body = min(choices)
        if base:
            delta = list(difflib.ndiff(known[base], lines))
            assert list(difflib.restore(delta, 1)) == known[base]
            assert list(difflib.restore(delta, 2)) == lines
        known[row['sha256']] = lines
        mode = 'ALL_LITERAL_SOURCE_DELTAS' if base else 'FULL_BASELINE'
        sections.append((row['sha256'], '\nSOURCE ' + row['sha256'] + ' ' + row['path'] + '\nMODE ' + mode + '\n' + body))
        records.append(dict(row, mode=mode, baseline_sha256=base or None, reading_state='CAPTURED_NOT_YET_READ'))
    packets = []
    text = ''
    ids = set()
    def emit():
        path = a.out / ('CEAROI_PHYS_LOG_limited-body-reading-%03d_v1.txt' % len(packets))
        path.write_text(text, encoding='utf-8')
        packets.append(dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), sources=sorted(ids)))
    for sha, section in sections:
        for line in section.splitlines(True):
            if text and len(text) + len(line) > 14000:
                emit()
                text = ''
                ids = set()
            text += line
            ids.add(sha)
    if text:
        emit()
    result = dict(identities=59, source_bytes=sum(r['bytes'] for r in records), records=records,
                  packets=packets, semantic_promotions=0, target_imports=0, target_executions=0,
                  world_cells_read=0, full_source_reading_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_limited-body-reading-index_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=59, packets=len(packets), source_bytes=result['source_bytes'])))


if __name__ == '__main__':
    dispatch(main)
