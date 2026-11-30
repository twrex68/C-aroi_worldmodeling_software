"""Documentation only: bind completed literal reading to exact source custody."""
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
R = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/patchersplit_r1/out/CEAROI_PHYS_LOG_s12-process_literature-roster_v1.json')
EXPECTED = '4c396d2072f28df8fc0035f2471db99c07b775da0d3bf77380500e5a0caf6c6b'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(R.read_bytes()) == EXPECTED
    roster = json.loads(R.read_text(encoding='utf-8-sig'))
    progress = A / 'CEAROI_PHYS_LOG_s12-process-read-progress_v1.txt'
    read = [int(n) for n in re.findall(r'\d+', progress.read_text(encoding='utf-8-sig'))]
    assert read == list(range(47)), read
    assert len(roster['identities']) == 144 and len(roster['families']) == 54
    assert len(roster['block_sources']) == 47
    packets = []
    for i, sources in enumerate(roster['block_sources']):
        p = R.parent / f'CEAROI_PHYS_LOG_s12-process_literature-reading-{i:03d}_v1.txt'
        raw = p.read_bytes()
        packets.append(dict(index=i, path=str(p), sha256=sha(raw), bytes=len(raw),
                            source_sha256=sources, reading_state='COMPLETE_LITERAL_PACKET_SEMANTIC_READ'))
    records = []
    for r in roster['identities']:
        p = Path(r['path'])
        raw = p.read_bytes()
        assert sha(raw) == r['sha256'], str(p)
        assert len(raw) == r['bytes'], str(p)
        indices = [i for i, sources in enumerate(roster['block_sources']) if r['sha256'] in sources]
        assert indices and r['mode'] == 'FULL_BASELINE', r
        records.append(dict(path=str(p), sha256=r['sha256'], bytes=len(raw), family=r['family'],
                            semantic_review='COMPLETE_SOURCE_BODY_READ',
                            source_mode=r['mode'], reading_packets=indices,
                            role='SOURCE_TRANSFORMATION_WITH_GENERATED_PAYLOAD_AND_GATE_LOGIC_WHERE_PRESENT',
                            evidence='CEAROI_PHYS_LOG_s12-process-source-evidence_v1.md',
                            source_capture=roster['source_capture'],
                            original_aliases=r['original'].get('all_aliases', []),
                            target_imported=False, target_executed=False,
                            runtime_adoption='NOT_INFERRED_FROM_SOURCE',
                            physical_validation='NOT_INFERRED_FROM_SOURCE'))
    note = A / 'CEAROI_PHYS_LOG_s12-process-source-evidence_v1.md'
    result = dict(schema='cearoi-source-body-coverage-v1', owner='process_literature',
                  scope='Parent-assigned disjoint 144-hash S12 patcher cohort only',
                  frozen_roster=dict(path=str(R), sha256=EXPECTED),
                  reading_progress=dict(path=str(progress), sha256=sha(progress.read_bytes()), packets=47),
                  evidence=dict(path=str(note), sha256=sha(note.read_bytes())),
                  identities=records, packets=packets,
                  counts=dict(paths=144, unique_hashes=len({r['sha256'] for r in records}),
                              families=54, full_source_bodies=144, fresh_rehash_matches=144),
                  source_only=True, targets_imported=0, targets_executed=0, world_cells_read=0,
                  limits=['Embedded generated source was read; no maker or generated target was run.',
                          'External patch/helper implementation is not established by a filename or hash.',
                          'Historical statements of approval or test success are source comments until receipt-bound.',
                          'No global audit-phase completion, parameter choice or terrain acceptance is implied.'])
    dest = a.out / 'CEAROI_PHYS_LOG_s12-process-source-coverage_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(counts=result['counts'], coverage_path=str(dest), coverage_sha256=sha(dest.read_bytes()),
                          source_only=True, targets_executed=0, world_cells_read=0)))


if __name__ == '__main__':
    dispatch(main)
