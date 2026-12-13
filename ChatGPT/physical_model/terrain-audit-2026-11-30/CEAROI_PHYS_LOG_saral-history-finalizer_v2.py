"""Finalize exact documentary custody after recorded actual ordered body reading."""
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path(__file__).parent
BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/hist_r2/out')
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/history_r1/out/CEAROI_PHYS_LOG_saral-history-index_v1.json')
EXPECTED = 'd116ad15f8efc9262c571310c09fecab317a6fa42828970de2e82571bd969d34'

def main(a):
    assert declared.record()['declaration']['no_world_region']
    index = json.loads(INDEX.read_text(encoding='utf-8-sig'))
    source = Path(index['source']['path'])
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == EXPECTED
    progress = A / 'CEAROI_PHYS_LOG_saral-history-read-progress_v1.txt'
    done = {int(s.strip().lstrip('\ufeff')) for s in progress.read_text(encoding='utf-8-sig').replace(',', '\n').splitlines() if s.strip()}
    assert done == set(range(52)), sorted(done)
    dictionary_path = BASE / 'CEAROI_PHYS_LOG_document-unique-lines_v1.jsonl'
    table = {r['line_id']: r for r in map(json.loads, dictionary_path.read_text(encoding='utf-8-sig').splitlines())}
    delta = next(r for r in map(json.loads, (BASE / 'CEAROI_PHYS_LOG_document-snapshot-deltas_v1.jsonl').read_text(encoding='utf-8-sig').splitlines()) if r['source_sha256'] == EXPECTED)
    ids = delta['insert_line_ids']
    lines = raw.splitlines(keepends=True)
    assert len(ids) == len(lines) == 3726
    blob = (BASE / 'CEAROI_PHYS_LOG_document-unique-lines_v1.bin').read_bytes()
    assert b''.join(blob[table[i]['offset']:table[i]['offset'] + table[i]['bytes']] for i in ids) == raw
    covered = []
    packs = []
    for p in index['packs']:
        covered.extend(range(p['first_line'], p['last_line'] + 1))
        pack_path = Path(p['path'])
        packs.append(dict(p, semantic_review='COMPLETE_ORDERED_DOCUMENTARY_BODY_READ', capture_sha256=hashlib.sha256(pack_path.read_bytes()).hexdigest()))
    assert covered == list(range(1, len(lines) + 1))
    occurrences = defaultdict(list)
    for line_number, lid in enumerate(ids, 1):
        occurrences[lid].append(line_number)
    records = []
    for lid in sorted(occurrences):
        t = table[lid]
        records.append(dict(line_id=lid, sha256=t['sha256'], bytes=t['bytes'], first_source_sha256=t['first_source_sha256'], first_source_path=t['first_source_path'], first_line=t['first_line'], ordered_source_lines=occurrences[lid], semantic_review='COMPLETE_ORDERED_DOCUMENTARY_BODY_READ'))
    report = dict(source=index['source'], semantic_review='COMPLETE_ORDERED_DOCUMENTARY_BODY_READ', source_rehashed_unchanged=True, exact_dictionary_reconstruction=True, ordered_lines=len(lines), unique_line_identities=len(records), packs_read=len(packs), packs=packs, records=records, reading_progress_sha256=hashlib.sha256(progress.read_bytes()).hexdigest(), evidence_note='CEAROI_PHYS_LOG_saral-history-evidence_v1.md', historical_claims_not_fresh_primary_receipts=True, current_adoption_not_inferred=True, numerical_targets_executed=False, world_arrays_read=False, code_coverage_not_inflated=True)
    out = a.out / 'CEAROI_PHYS_LOG_saral-history-coverage_v1.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(source_sha256=EXPECTED, source_bytes=len(raw), ordered_lines=len(lines), unique_line_identities=len(records), packs_read=len(packs), source_unchanged=True, targets_executed=False, output_bytes=out.stat().st_size)))

if __name__ == '__main__':
    dispatch(main)
