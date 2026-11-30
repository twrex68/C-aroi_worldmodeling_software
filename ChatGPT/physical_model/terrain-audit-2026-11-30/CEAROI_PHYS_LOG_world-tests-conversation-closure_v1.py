"""Metadata closure for completed manual test-source reading. No target imports/runs."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).parent
PACKETS = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/testssplit_r1/out')
ROSTER = PACKETS / 'CEAROI_PHYS_LOG_world-tests-conversation-roster_v1.json'
EXPECTED = '267b66256aa0c58970c6db089f573f644563dd0e1707444f14fe9b71d3f2263f'
NOTES = HERE / 'CEAROI_PHYS_LOG_world-tests-conversation-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    identities = roster['identities']
    assert len(identities) == 42 and len(roster['families']) == 32
    assert len({r['sha256'] for r in identities}) == 42
    notes = {}
    for number, line in enumerate(NOTES.read_text(encoding='utf-8').splitlines(), 1):
        if line.startswith('- '):
            match = re.match(r'- ([^,]+), SHA([0-9a-f]{8}):\s*(.*)', line)
            assert match, (number, line)
            name, prefix, description = match.groups()
            assert prefix not in notes
            notes[prefix] = (name, number, description)
    assert len(notes) == 42
    packets = []
    for index in range(18):
        path = PACKETS / f'CEAROI_PHYS_LOG_world-tests-conversation-reading-{index:03d}_v1.txt'
        blob = path.read_bytes()
        packets.append(dict(index=index, path=str(path), bytes=len(blob), sha256=sha(blob),
                            source_sha256=roster['block_sources'][index],
                            reading_state='COMPLETE_ORDERED_BASELINE_OR_ALL_LITERAL_DELTAS_WITH_CONTINUATIONS_READ'))
    completed = set()
    rows = []
    for index, item in enumerate(identities):
        path = Path(item['path'])
        blob = path.read_bytes()
        assert len(blob) == item['bytes'] and sha(blob) == item['sha256']
        name, line, operations = notes[item['sha256'][:8]]
        assert path.name == name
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
                         source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_WORLD_ARRAYS_NOT_OPENED',
                         historical_run_attribution='TEST_SOURCE_SEMANTICS_ONLY_NO_FRESH_TEST_OR_PRIMARY_APPROVAL_VERIFICATION',
                         current_authority='NOT_ESTABLISHED_BY_TEST_SOURCE_READING',
                         test_or_helper_imported=False, test_or_helper_executed=False))
        completed.add(item['sha256'])
    result = dict(schema='world-tests-conversation-source-semantic-coverage-v1', count=42, unique_sha256=42,
                  families=32, full_literal_bodies=33, exact_baseline_all_literal_deltas=9,
                  source_bytes=sum(r['bytes'] for r in rows), packets=18,
                  reading_characters=roster['reading_characters'], roster_path=str(ROSTER),
                  roster_sha256=EXPECTED, manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  external_prior_baselines=0, all_delta_baselines_closed_earlier_in_frozen_order=True,
                  packet_custody=packets, records=rows, audited_targets_imported=False,
                  audited_targets_executed=False, terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Frozen42 whole-family subset of root test85 only; no transitive dependency or broader-project completeness claim.')
    out = HERE / 'CEAROI_PHYS_LOG_world-tests-conversation-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=42, families=32, source_bytes=result['source_bytes'],
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          manual_notes_sha256=result['manual_notes_sha256'])))


if __name__ == '__main__':
    main()
