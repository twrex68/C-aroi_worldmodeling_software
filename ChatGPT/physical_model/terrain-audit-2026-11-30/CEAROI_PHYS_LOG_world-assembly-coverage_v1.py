"""Record four complete manual assembly-source readings with fresh hashes."""
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


ROLES = {
    'c1_world_master_vN.py': 'Manifest-bound historical707m source sampler, durable tile IO and nontransactional whole-output finalization; no ocean bed or50m generation.',
    'c1_world_raster_2km_vN.py': 'Spherical area-overlap master reduction, dominant categorical aggregation, dependency/replay/finalization interfaces; no physical evolution.',
    'c1_world_stitch_vN.py': 'Historical65km forward native-area binning, fractions/caps/extrema/relief reporting and coarse connectivity gates.',
    'cearoi_world_stitch_lib_vN.py': 'Native-footprint filtering/sampling, global tile frames, dominant water identity, source caches/dependencies and per-tile custody.',
}


def main(a):
    assert declared.record()['declaration']['no_world_region']
    path = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/directsplit_r1/out/CEAROI_PHYS_LOG_direct-root-roster_v1.json')
    raw_roster = path.read_bytes()
    assert hashlib.sha256(raw_roster).hexdigest() == 'a9fe3a8419d64bdf433dfb3ba291a02f3e6004ea10dcd7ef761822e5a1c30109'
    rows = json.loads(raw_roster)['identities']
    assert len(rows) == 4
    records = []
    for row in rows:
        raw = Path(row['path']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['sha256'] and len(raw) == row['bytes']
        records.append(dict(**row, state='COMPLETE_SOURCE_BODY_READ',
                            actual_role=ROLES[row['family']],
                            evidence='CEAROI_PHYS_LOG_world-assembly-source-evidence_v1.md',
                            target_imported=False, target_executed=False, world_payloads_opened=False,
                            historical_runtime='NOT_ESTABLISHED_BY_SOURCE_READING',
                            current_adoption='NOT_ADOPTED_BY_THIS_AUDIT'))
    result = dict(roster=str(path), records=records, identities=len(records),
                  source_bytes=sum(r['bytes'] for r in records), fresh_hash_matches=len(records),
                  complete_first_bodies=4, reading_packets=[0, 1, 2, 3, 4, 5],
                  semantic_reading_complete=True, target_executions=0,
                  all_project_source_complete=False)
    (a.out / 'CEAROI_PHYS_LOG_world-assembly-source-coverage_v1.json').write_text(
        json.dumps(result, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
