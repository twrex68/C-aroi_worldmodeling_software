"""Owned custody closure for manually read frozen161; never imports audit targets."""
import hashlib
import json
from pathlib import Path
import re
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

HERE = Path(__file__).parent
INDEX = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/cscratchcapture_r1/out/CEAROI_PHYS_LOG_scratch-conversation-next-source-reading-index_v1.json')
INDEX_SHA = '3018a9a8a3a021ad5393c6d9104cfcc67467460ff6985984d6bfd82697b38346'
NOTES = HERE / 'CEAROI_PHYS_LOG_scratch-conversation-next-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(INDEX.read_bytes()) == INDEX_SHA
    index = json.loads(INDEX.read_text(encoding='utf-8'))
    assert index['identity_count'] == 161 and index['source_bytes'] == 827867
    scope = Path(index['source_scope'])
    assert sha(scope.read_bytes()) == index['source_scope_sha256']
    assert index['errors'] == [] and index['fresh_complete_shared_overlap'] == []
    notes = {}
    for line_no, line in enumerate(NOTES.read_text(encoding='utf-8-sig').splitlines(), 1):
        match = re.match(r'- ([0-9a-f]{8}) ([^:]+):\s*(.*)', line)
        if match:
            prefix, name, operations = match.groups()
            assert prefix not in notes, prefix
            notes[prefix] = (name, operations, line_no)
    assert len(notes) == 161, len(notes)
    packets = []
    for p in index['packets']:
        blob = Path(p['path']).read_bytes()
        assert sha(blob) == p['sha256'] and len(blob) == p['bytes']
        packets.append(dict(p, semantic_review='COMPLETE_ORDERED_LITERAL_BODY_WITH_CONTINUATIONS_READ'))
    assert [p['number'] for p in packets] == list(range(49))
    seen = set()
    rows = []
    for item in index['identities']:
        raw = Path(item['path']).read_bytes()
        retained = Path(item['source_capture_path']).read_bytes()
        assert raw == retained and sha(raw) == item['sha256'] and len(raw) == item['bytes']
        normalized = raw.decode(item['encoding']).replace('\r\r\n', '\n').replace('\r\n', '\n')
        assert sha(normalized.encode('utf-8')) == item['normalized_utf8_sha256']
        name, operations, line_no = notes[item['sha256'][:8]]
        assert Path(name).name == Path(item['path']).name, (name, item['path'])
        if item['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert item['baseline_sha256'] in seen, item['sha256']
            state = 'FULL_BASELINE_PLUS_COMPLETE_DELTA_READ'
        else:
            assert item['mode'] == 'FULL_BASELINE' and item['baseline_sha256'] is None
            state = 'COMPLETE_SOURCE_BODY_READ'
        packet_ids = [p['number'] for p in packets if item['sha256'] in p['sources']]
        assert packet_ids
        row = dict(item, semantic_review=state, packet_indices=packet_ids,
                   manual_notes_path=str(NOTES), manual_notes_line=line_no,
                   manual_operations_and_limits=operations,
                   fresh_source_and_capture_exact=True,
                   source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_WORLD_ARRAYS_NOT_OPENED',
                   historical_run_attribution='SOURCE_SEMANTICS_ONLY_NOT_FRESH_RUN_OR_PRIMARY_APPROVAL_PROOF',
                   current_authority='NOT_ESTABLISHED_BY_SOURCE_READING',
                   audited_target_imported=False, audited_target_executed=False)
        rows.append(row)
        seen.add(item['sha256'])
    assert len(seen) == 161 and sum(r['bytes'] for r in rows) == 827867
    modes = {m: sum(r['mode'] == m for r in rows) for m in ('FULL_BASELINE', 'ALL_LITERAL_SOURCE_DELTAS')}
    assert modes == dict(FULL_BASELINE=133, ALL_LITERAL_SOURCE_DELTAS=28)
    result = dict(schema='scratch-conversation-next-source-semantic-coverage-v1', count=161,
                  unique_sha256=161, families=114, source_bytes=827867,
                  full_literal_bodies=133, exact_baseline_all_literal_deltas=28,
                  packets=49, reading_characters=index['characters'],
                  source_scope_path=str(scope), source_scope_sha256=index['source_scope_sha256'],
                  capture_index_path=str(INDEX), capture_index_sha256=INDEX_SHA,
                  manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  packet_custody=packets, records=rows, audited_targets_imported=False,
                  audited_targets_executed=False, world_arrays_opened=False,
                  terrain_generated=False, source_or_canon_modified=False,
                  delta_custody='Capture proved exact normalized-text reconstruction; raw original bytes separately hash/length verified. All baselines occur earlier in this reviewed cohort.',
                  scope_limit='Frozen scratch161 only; no transitive source closure, historical run verification, source admission or author acceptance inferred.')
    out = a.out / 'CEAROI_PHYS_LOG_scratch-conversation-next-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=161, families=114, bytes=827867,
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          manual_notes_sha256=result['manual_notes_sha256'])))


if __name__ == '__main__':
    dispatch(main)
