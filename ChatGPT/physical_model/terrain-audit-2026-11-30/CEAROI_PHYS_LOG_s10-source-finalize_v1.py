"""Documentation only: exact full-body reading closure of the frozen S10 scope."""
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

A = Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/.claude/worktrees/obligations-registry/ChatGPT/physical_model/terrain-audit-2026-11-30')
SCOPE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r30/out/CEAROI_PHYS_LOG_s10-source-scope_v1.json')
EXPECTED = '3cd72e5be53bb02c4e9c770bbe40c69819a83d2039ae756b477409f5f75ad0b2'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    assert sha(SCOPE) == EXPECTED
    scope = json.loads(SCOPE.read_text(encoding='utf-8-sig'))
    progress = A / 'CEAROI_PHYS_LOG_s10-read-progress_v1.txt'
    actual = [int(n) for n in re.findall(r'\d+', progress.read_text(encoding='utf-8-sig'))]
    assert actual == list(range(21)), actual
    assert scope['counts']['pending'] == scope['counts']['captured'] == 88
    for packet in scope['packets']:
        assert sha(Path(packet['path'])) == packet['sha256'], packet['index']
    records = []
    for record in scope['pending']:
        p = Path(record['path'])
        assert sha(p) == record['sha256'], str(p)
        assert sha(Path(record['source_capture_path'])) == record['sha256']
        indices = [p['index'] for p in scope['packets'] if record['sha256'] in p['source_hashes']]
        assert indices
        records.append(dict(path=str(p), sha256=record['sha256'], bytes=record['bytes'],
                            family=record['family'], semantic_review='COMPLETE_SOURCE_BODY_READ',
                            reading_packets=indices, mode='FULL_LITERAL_SOURCE_BODY',
                            all_aliases=record['aliases'], matching_s10_aliases=record['matching_s10_aliases'],
                            evidence='CEAROI_PHYS_LOG_s10-source-evidence_v1.md',
                            target_imported=False, target_executed=False,
                            current_adoption='NOT_INFERRED_FROM_SOURCE',
                            scientific_validation='NOT_INFERRED_FROM_SOURCE'))
    note = A / 'CEAROI_PHYS_LOG_s10-source-evidence_v1.md'
    result = dict(schema='cearoi-source-body-coverage-v1', scope='88 new full bodies from the normalized all-alias S10 scope; five prior full-body identities retained separately',
                  scope_path=str(SCOPE), scope_sha256=EXPECTED,
                  shared_cutoff_sha256=scope['shared_cutoff_sha256'],
                  identities=records, packets=scope['packets'],
                  prior_full=scope['prior_full'],
                  counts=dict(all_alias_selected=93, prior_full=5, paths=88,
                              unique_hashes=len({r['sha256'] for r in records}),
                              families=len({r['family'] for r in records}),
                              fresh_rehash_matches=88, full_source_bodies=88,
                              source_bytes=sum(r['bytes'] for r in records), reading_packets=21),
                  manual_notes_path=str(note), manual_notes_sha256=sha(note),
                  progress_sha256=sha(progress), source_only=True,
                  targets_imported=0, targets_executed=0, world_cells_read=0,
                  limits=['Actual source and embedded generated replacements read; no target imports or executions.',
                          'Documentary approval and run claims need primary evidence; no current authority inferred.',
                          'No transitive body, data-array or global audit-phase closure implied.'])
    dest = a.out / 'CEAROI_PHYS_LOG_s10-source-coverage_v1.json'
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(counts=result['counts'], coverage_path=str(dest), coverage_sha256=sha(dest),
                          source_only=True, targets_executed=0, world_cells_read=0)))


if __name__ == '__main__':
    dispatch(main)
