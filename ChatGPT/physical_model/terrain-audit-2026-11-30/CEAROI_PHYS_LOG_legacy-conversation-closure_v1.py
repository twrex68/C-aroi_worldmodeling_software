"""Bind finished frozen legacy source reading; stdlib only, no target import/run."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).parent
PACKETS = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/legacysplit_r2/out')
ROSTER = PACKETS / 'CEAROI_PHYS_LOG_legacy-conversation-roster_v1.json'
EXPECTED = '13d5f58db612bab354848b184fffdc220e4cb521b5bdc476ff389ab13b18e0fe'
NOTES = HERE / 'CEAROI_PHYS_LOG_legacy-conversation-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    ids = roster['identities']
    assert len(ids) == 23 and len(roster['families']) == 13
    assert len({r['sha256'] for r in ids}) == 23
    notes = {}
    for number, line in enumerate(NOTES.read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('- '):
            match = re.match(r'- ([^,]+), SHA([0-9a-f]{8}):\s*(.*)', line)
            assert match, (number, line)
            name, prefix, description = match.groups()
            assert name not in notes
            notes[name] = (number, prefix, description)
    assert len(notes) == 23 and set(notes) == {Path(r['path']).name for r in ids}
    packets = []
    for index in range(10):
        path = PACKETS / f'CEAROI_PHYS_LOG_legacy-conversation-reading-{index:03d}_v1.txt'
        blob = path.read_bytes()
        packets.append(dict(index=index, path=str(path), bytes=len(blob), sha256=sha(blob),
                            source_sha256=roster['block_sources'][index],
                            reading_state='COMPLETE_ORDERED_BASELINE_OR_ALL_LITERAL_DELTAS_WITH_CONTINUATIONS_READ'))
    completed = set()
    rows = []
    for index, item in enumerate(ids):
        path = Path(item['path'])
        blob = path.read_bytes()
        assert len(blob) == item['bytes'] and sha(blob) == item['sha256']
        line, prefix, operations = notes[path.name]
        assert item['sha256'].startswith(prefix)
        baseline = item.get('baseline_sha256')
        if item['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert baseline in completed, ('Unclosed earlier exact baseline', baseline)
        else:
            assert item['mode'] == 'FULL_BASELINE' and baseline is None
        packet_ids = [p['index'] for p in packets if item['sha256'] in p['source_sha256']]
        assert packet_ids
        rows.append(dict(index=index, sha256=item['sha256'], path=str(path), bytes=len(blob),
                         family=item['family'], aliases=item['original']['aliases'],
                         mode=item['mode'], baseline_sha256=baseline,
                         semantic_review='COMPLETE_LITERAL_BODY_READ' if baseline is None else 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ',
                         manual_operations_and_limits=operations, manual_notes_path=str(NOTES),
                         manual_notes_line=line, packet_indices=packet_ids,
                         source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_DATA_ARRAYS_NOT_OPENED',
                         historical_run_attribution='SOURCE_SEMANTICS_ONLY_NOT_NEW_RUNTIME_OR_PRIMARY_APPROVAL_VERIFICATION',
                         current_authority='NOT_ESTABLISHED_BY_SOURCE_READING', target_imported=False, target_executed=False))
        completed.add(item['sha256'])
    result = dict(schema='legacy-conversation-source-semantic-coverage-v1', count=23, unique_sha256=23,
                  families=13, full_literal_bodies=15, exact_baseline_all_literal_deltas=8,
                  source_bytes=sum(r['bytes'] for r in rows), packets=10,
                  reading_characters=roster['reading_characters'], roster_path=str(ROSTER),
                  roster_sha256=EXPECTED, manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  external_prior_baselines=0, all_delta_baselines_closed_earlier_in_frozen_order=True,
                  packet_custody=packets, records=rows, audited_targets_imported=False,
                  audited_targets_executed=False, terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Frozen23 only; no transitive dependency or external payload expansion; no broader project completeness claim.')
    out = HERE / 'CEAROI_PHYS_LOG_legacy-conversation-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=23, families=13, source_bytes=result['source_bytes'],
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          manual_notes_sha256=result['manual_notes_sha256'])))


if __name__ == '__main__':
    main()
