"""Freeze exact REPORT.md documents and retain bounded reading packets."""
import csv
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


CATALOG = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/notes_r1/out/CEAROI_PHYS_LOG_notes-catalog_v1.csv')
CATALOG_SHA = '475a78e3bd81ad0bf6e196f5aad59a4ca7c035b195089f29e7bbff0cf80e618c'
ROOTS = {'PROJECT': Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'),
         'FSTORE': Path('F:/LP-terrain')}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert hashlib.sha256(CATALOG.read_bytes()).hexdigest() == CATALOG_SHA
    grouped = defaultdict(list)
    with CATALOG.open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle):
            if row['sha256'] and re.search(r'(^|[/\\])REPORT\.md$', row['path'], re.I):
                grouped[row['sha256']].append(row)
    records, errors, parts, packet_sources = [], [], [], []
    packet, seen = '', set()
    for sha, aliases in sorted(grouped.items()):
        attempts = []
        for row in aliases:
            path = ROOTS[row['root']] / row['path']
            try:
                raw = path.read_bytes()
                actual = hashlib.sha256(raw).hexdigest()
                assert actual == sha, 'frozen_hash_changed:' + actual
                break
            except (OSError, AssertionError) as exc:
                attempts.append(dict(path=str(path), error=str(exc)))
        else:
            errors.append(dict(sha256=sha, aliases=aliases, attempts=attempts))
            continue
        number = len(records)
        copy = a.out / ('CEAROI_PHYS_LOG_report-original-%03d_v1.txt' % number)
        copy.write_bytes(raw)
        text = raw.decode('utf-8-sig').replace('\r\n', '\n')
        redactions = []

        def safe_url(match):
            url = match.group(0)
            if re.search(r'x-amz-|(?:access_)?token=|signature=|api[_-]?key=', url, re.I):
                redactions.append(dict(sha256=hashlib.sha256(url.encode()).hexdigest(), chars=len(url)))
                return '[CREDENTIAL-BEARING-URL-REDACTED]'
            return url

        displayed = re.sub(r'https?://[^\s<>"\)]+', safe_url, text)
        header = '\nDOCUMENT %03d SHA %s SOURCE %s\n' % (number, sha, path)
        for line in (header + displayed + '\nEND_DOCUMENT %03d\n' % number).splitlines(True):
            if packet and len(packet) + len(line) > 14000:
                parts.append(packet)
                packet_sources.append(sorted(seen))
                packet, seen = '', set()
            packet += line
            seen.add(sha)
        records.append(dict(number=number, sha256=sha, bytes=len(raw), aliases=aliases,
                            path=str(path), retained_original=str(copy), attempts=attempts,
                            credential_url_redactions=redactions,
                            semantic_state='CAPTURED_NOT_YET_READ', historical_execution='NOT_ESTABLISHED'))
    if packet:
        parts.append(packet)
        packet_sources.append(sorted(seen))
    packets = []
    for number, text in enumerate(parts):
        path = a.out / ('CEAROI_PHYS_LOG_report-reading-%03d_v1.txt' % number)
        path.write_text(text, encoding='utf-8')
        packets.append(dict(number=number, path=str(path), chars=len(text),
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                            sources=packet_sources[number]))
    result = dict(scope='EXACT_ALL_ALIAS_REPORT_MD_IN_FROZEN_TERRAIN_NOTES_CATALOG',
                  catalog=str(CATALOG), catalog_sha256=CATALOG_SHA,
                  selected_identities=len(grouped), records=records, capture_errors=errors,
                  source_bytes=sum(r['bytes'] for r in records), packets=packets,
                  target_imports=0, target_executions=0, world_cells_read=0,
                  semantic_review_complete=False, all_documents_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_report-document-capture_v1.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(selected=len(grouped), captured=len(records), errors=len(errors),
                          packets=len(packets), source_bytes=result['source_bytes'])))


if __name__ == '__main__':
    dispatch(main)
