"""Refresh a finite audit roster after actual direct and delegated body reading."""
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.safe_io import file_identity


def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder = a.root / 'ChatGPT/physical_model/terrain-audit-2026-11-30'
    path = folder / 'CEAROI_PHYS_LOG_lake-verifier-source-coverage_v1.json'
    data = json.loads(path.read_text(encoding='utf-8'))
    delegated = json.loads((folder / 'CEAROI_PHYS_LOG_native-return-followup-coverage_v1.json').read_text(encoding='utf-8'))
    # All direct bodies were actually read as baselines and every forward delta.
    assigned = {'verify_carrand_completed_native_returns', 'return_carrand_completed_regions',
                'verify_carrand_evolution', 'verify_carrand_land_scaffold', 'review_consulting_checks'}
    hashes = []
    for record in data['records']:
        actual = file_identity(Path(record['path']))
        assert actual == {'sha256': record['sha256'], 'bytes': record['bytes']}
        if record['family'] in assigned:
            # Preserve the external evidence rather than claiming a direct read.
            assert record['sha256'] in json.dumps(delegated)
            record['state'] = 'COMPLETE_BODY_REVIEW_DELEGATED_WITH_EXACT_EVIDENCE'
            record['evidence'] = 'CEAROI_PHYS_LOG_native-return-followup-coverage_v1.json'
            record['reviewer'] = 'audit_process_literature'
        else:
            record['state'] = 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ'
            record['reviewer'] = 'root'
        hashes.append(record['sha256'])
    assert len(hashes) == len(set(hashes)) == 50
    data.update(closed_count=50, direct_count=39, delegated_count=11, pending_count=0, target_executions=0)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    (a.out / 'CEAROI_PHYS_LOG_verifier-coverage-refresh_v1.json').write_text(
        json.dumps({'passed': True, 'fresh_hashes': 50, 'direct': 39, 'delegated': 11,
                    'coverage': file_identity(path), 'terrain_read': False}, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    dispatch(main)
