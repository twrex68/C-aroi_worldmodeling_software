"""Record completed frozen source reading; no audited imports or execution."""
import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).parent
PACKETS = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/directlatesplit_r1/out')
ROSTER = PACKETS / 'CEAROI_PHYS_LOG_direct-conversation-roster_v1.json'
EXPECTED = '1d43433e1d484f84b1071971bcf954c701e8c4582a9acb2f1acb017a330525cb'
NOTES = HERE / 'CEAROI_PHYS_LOG_direct-conversation-reading-progress_v1.md'
SHARED = HERE / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    ids = roster['identities']
    assert len(ids) == 56 and len(roster['families']) == 37
    assert len({x['sha256'] for x in ids}) == 56
    notes = {}
    for number, line in enumerate(NOTES.read_text(encoding='utf-8').splitlines(), 1):
        if not line.startswith('- '):
            continue
        match = re.match(r'- ([^,]+), SHA([0-9a-f]{8}):\s*(.*)', line)
        assert match, (number, line)
        name, prefix, description = match.groups()
        assert name not in notes
        notes[name] = (number, prefix, description)
    assert len(notes) == 56 and set(notes) == {Path(r['path']).name for r in ids}
    shared_blob = SHARED.read_bytes()
    shared = list(csv.DictReader(io.StringIO(shared_blob.decode('utf-8-sig'))))
    allowed = {'COMPLETE_SOURCE_BODY_READ', 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
               'COMPLETE_SOURCE_BODY_OR_ALL_LITERAL_DELTAS_READ', 'COMPLETE_LITERAL_BODY_READ',
               'FULL_OPERATIVE_BODY_READ', 'BASELINE_PLUS_ALL_LITERAL_DELTAS_READ'}
    prior = {}
    known = {x['sha256'] for x in ids}
    for item in ids:
        base = item.get('baseline_sha256')
        if base and base not in known:
            matches = [row for row in shared if row['sha256'] == base and row['semantic_review'] in allowed]
            assert matches, ('No exact prior body closure', base)
            prior[base] = matches
    assert len(prior) == 3
    packets = []
    for index in range(18):
        path = PACKETS / f'CEAROI_PHYS_LOG_direct-conversation-reading-{index:03d}_v1.txt'
        blob = path.read_bytes()
        packets.append(dict(index=index, path=str(path), bytes=len(blob), sha256=sha(blob),
                            source_sha256=roster['block_sources'][index],
                            reading_state='COMPLETE_ORDERED_BODY_OR_ALL_LITERAL_DELTAS_WITH_CONTINUATIONS_READ'))
    rows = []
    completed = set(prior)
    for index, item in enumerate(ids):
        path = Path(item['path'])
        blob = path.read_bytes()
        assert len(blob) == item['bytes'] and sha(blob) == item['sha256']
        number, prefix, description = notes[path.name]
        assert item['sha256'].startswith(prefix)
        baseline = item.get('baseline_sha256')
        if item['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert baseline in completed, ('Unclosed baseline order', item)
        else:
            assert item['mode'] == 'FULL_BASELINE' and not baseline
        packet_ids = [p['index'] for p in packets if item['sha256'] in p['source_sha256']]
        assert packet_ids
        rows.append(dict(index=index, sha256=item['sha256'], path=str(path), bytes=len(blob),
                         family=item['family'], aliases=item['original']['aliases'],
                         mode=item['mode'], baseline_sha256=baseline,
                         semantic_review='COMPLETE_LITERAL_BODY_READ' if not baseline else 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
                         manual_operations_and_limits=description,
                         manual_notes_path=str(NOTES), manual_notes_line=number,
                         packet_indices=packet_ids,
                         source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_DATA_PAYLOADS_NOT_OPENED',
                         historical_run_attribution='SOURCE_SEMANTICS_ONLY_NOT_NEW_RUNTIME_OR_PRIMARY_APPROVAL_VERIFICATION',
                         current_authority='NOT_ESTABLISHED_BY_SOURCE_READING',
                         target_imported=False, target_executed=False))
        completed.add(item['sha256'])
    result = dict(schema='direct-v3-conversation-source-semantic-coverage-v1', count=56, unique_sha256=56,
                  families=37, full_literal_bodies=41, exact_baseline_all_literal_deltas=15,
                  source_bytes=sum(r['bytes'] for r in rows), packets=18,
                  reading_characters=roster['reading_characters'], roster_path=str(ROSTER),
                  roster_sha256=EXPECTED, manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  prior_baseline_context=prior, shared_path=str(SHARED),
                  shared_snapshot_sha256=sha(shared_blob), shared_snapshot_rows=len(shared),
                  packet_custody=packets, records=rows, audited_targets_imported=False,
                  audited_targets_executed=False, terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Exact frozen56 only; no transitive dependency expansion or whole-project completeness claim.')
    out = HERE / 'CEAROI_PHYS_LOG_direct-conversation-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=56, families=37, source_bytes=result['source_bytes'],
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          manual_notes_sha256=result['manual_notes_sha256'], shared_snapshot_rows=len(shared))))


if __name__ == '__main__':
    main()
