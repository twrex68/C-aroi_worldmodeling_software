"""Bind59 actual complete readings to fresh exact bytes, without target execution."""
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    note = audit / 'CEAROI_PHYS_LOG_limited-body-source-evidence_v1.md'
    index = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/limitedcapture_r1/out/CEAROI_PHYS_LOG_limited-body-reading-index_v1.json')
    idx = json.loads(index.read_text(encoding='utf-8'))
    assert idx['identities'] == len(idx['records']) == 59
    assert len(idx['packets']) == 12
    text = note.read_text(encoding='utf-8')
    assert '\u2014' not in text
    for packet in idx['packets']:
        assert sha(Path(packet['path'])) == packet['sha256']
    known = set()
    records = []
    for row in idx['records']:
        p = Path(row['path'])
        assert sha(p) == sha(Path(row['retained_original'])) == row['sha256']
        assert p.stat().st_size == row['bytes']
        assert row['sha256'][:8] in text
        if row['mode'] == 'ALL_LITERAL_SOURCE_DELTAS':
            assert row['baseline_sha256'] in known
        else:
            assert row['mode'] == 'FULL_BASELINE' and row['baseline_sha256'] is None
        known.add(row['sha256'])
        records.append(dict(sha256=row['sha256'], path=str(p), bytes=row['bytes'],
            family=row['family'], state='COMPLETE_LITERAL_BODY_READ',
            review_mode=row['mode'], baseline_sha256=row['baseline_sha256'],
            prior_limited_state=row['semantic_review'], prior_limited_basis=row['coverage_basis'],
            evidence=note.name, target_execution='NOT_RUN_BY_AUDIT', physical_acceptance='NOT_INFERRED'))
    assert len(known) == 59
    result = dict(records=records, identities=59, source_bytes=sum(r['bytes'] for r in records),
        index=str(index), index_sha256=sha(index), evidence_sha256=sha(note),
        semantic_basis='Root read every literal line of packets000-011, complete baselines and all deltas.',
        fresh_source_hashes=59, packet_hashes=12, prior_limited_state_upgrades_only=True,
        source_body_reading_complete=True, all_project_source_complete=False,
        targets_imported=0, targets_executed=0, world_cells_read=0)
    (a.out / 'CEAROI_PHYS_LOG_limited-body-source-coverage_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=59, packets=12, source_bytes=result['source_bytes'])))


if __name__ == '__main__':
    dispatch(main)
