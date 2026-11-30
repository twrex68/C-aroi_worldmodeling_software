"""Close exact manually read scratch002 source custody; stdlib only, no targets."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).parent
CAPTURE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/scratchcapture_r1/out')
ROSTER = CAPTURE / 'CEAROI_PHYS_LOG_scratch-batch002-roster_v1.json'
EXPECTED = '3927a796ad843d109ced28cc7808a54fbe272c8d127bd693b4810b5b67728704'
NOTES = HERE / 'CEAROI_PHYS_LOG_scratch-batch002-reading-progress_v1.md'


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    assert sha(ROSTER.read_bytes()) == EXPECTED
    roster = json.loads(ROSTER.read_text(encoding='utf-8'))
    assert roster['identities'] == 100 and roster['families'] == 59
    notes = {}
    for number, line in enumerate(NOTES.read_text(encoding='utf-8-sig').splitlines(), 1):
        match = re.match(r'- ([0-9a-f]{8}) ([^:]+):\s*(.*)', line)
        if not match:
            continue
        prefix, name, operations = match.groups()
        assert prefix not in notes, prefix
        notes[prefix] = (name, operations, number)
    assert len(notes) == 100, len(notes)
    packets = []
    for packet in roster['packets']:
        path = Path(packet['path'])
        blob = path.read_bytes()
        assert sha(blob) == packet['sha256'] and len(blob) == packet['bytes']
        packets.append(dict(packet, semantic_reading='COMPLETE_ORDERED_LITERAL_BODY_WITH_CONTINUATIONS_READ'))
    assert len(packets) == 38
    rows = []
    for index, item in enumerate(roster['records']):
        path = Path(item['path'])
        blob = path.read_bytes()
        retained = Path(item['source_capture_path']).read_bytes()
        assert blob == retained
        assert sha(blob) == item['sha256'] and len(blob) == item['bytes']
        name, operations, line = notes[item['sha256'][:8]]
        assert Path(name).name == path.name, (name, path.name)
        packet_ids = [p['index'] for p in packets if item['sha256'] in p['source_hashes']]
        assert packet_ids
        rows.append(dict(index=index, sha256=item['sha256'], path=str(path), bytes=len(blob),
                         aliases=item['aliases'], family=item['family'], mode='FULL_SOURCE_BODY',
                         semantic_review='COMPLETE_LITERAL_BODY_READ',
                         manual_operations_and_limits=operations, manual_notes_path=str(NOTES),
                         manual_notes_line=line, packet_indices=packet_ids,
                         source_capture_path=item['source_capture_path'],
                         fresh_source_and_capture_exact=True,
                         source_data_versions_status='LITERAL_REFERENCES_READ_IN_CONTEXT_WORLD_ARRAYS_NOT_OPENED',
                         historical_run_attribution='SOURCE_SEMANTICS_ONLY_NOT_FRESH_RUN_OR_PRIMARY_APPROVAL_PROOF',
                         current_authority='NOT_ESTABLISHED_BY_SOURCE_READING',
                         audited_target_imported=False, audited_target_executed=False))
    assert sum(r['bytes'] for r in rows) == 528606
    assert len({r['sha256'] for r in rows}) == 100
    result = dict(schema='scratch-batch002-source-semantic-coverage-v1', count=100, unique_sha256=100,
                  families=59, source_bytes=528606, full_literal_bodies=100,
                  exact_baseline_all_literal_deltas=0, packets=38,
                  reading_characters=roster['reading_characters'], roster_path=str(ROSTER),
                  roster_sha256=EXPECTED, source_scope_path=roster['scope_path'],
                  source_scope_sha256=roster['scope_sha256'], family_map_path=roster['family_map_path'],
                  family_map_sha256=roster['family_map_sha256'],
                  manual_notes_path=str(NOTES), manual_notes_sha256=sha(NOTES.read_bytes()),
                  capture_job='au122/scratchcapture_r1', prior_exact_overlap=roster['prior_exact_overlap'],
                  packet_custody=packets, records=rows, audited_targets_imported=False,
                  audited_targets_executed=False, terrain_generated=False, source_or_canon_modified=False,
                  scope_limit='Corrected frozen scratch batch002 only; no transitive dependency, historical execution, author acceptance or broader-project completeness claim.')
    out = HERE / 'CEAROI_PHYS_LOG_scratch-batch002-source-coverage_v1.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(count=100, families=59, source_bytes=528606,
                          coverage_bytes=out.stat().st_size, coverage_sha256=sha(out.read_bytes()),
                          manual_notes_sha256=result['manual_notes_sha256'])))


if __name__ == '__main__':
    main()
