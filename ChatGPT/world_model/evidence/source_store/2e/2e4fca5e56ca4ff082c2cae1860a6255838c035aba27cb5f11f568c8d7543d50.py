"""Bind required preparations and completed native returns using metadata only.

This can run alongside erosion: it never opens an array or edits live profiles.
Missing terminal returns are recorded, never replaced by partial checkpoints.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
from carrand_durable_metadata_v1 import save

ROOT = Path(__file__).resolve().parents[3]
E = 'ChatGPT/world_model/evidence/'


def ref(path):
    path = str(path).replace('\\', '/')
    data = (ROOT / path).read_bytes()
    return dict(path=path, bytes=len(data), sha256=hashlib.sha256(data).hexdigest())


def read(reference):
    assert reference['path'].endswith('.json'), 'Metadata-only planner'
    actual = ref(reference['path'])
    assert actual['sha256'] == reference['sha256'], reference['path']
    if 'bytes' in reference:
        assert actual['bytes'] == reference['bytes'], reference['path']
    return json.loads((ROOT / reference['path']).read_text(encoding='utf-8-sig'))


def build(latest_proof):
    membership_ref = ref(E+'carrand_prepared_fit_membership_verified_v1.work/CARRAND_PREPARED_FIT_MEMBERSHIP_VERIFIED_v1.json')
    membership_proof = read(membership_ref)
    assert membership_proof['passed'] and membership_proof['full_prepared_fit_membership_complete']
    original_ref = membership_proof['inputs']['candidate']
    original = read(original_ref)
    texture_ref = ref(E+'carrand_texture_preparation_verified_v2.work/CARRAND_TEXTURE_PREPARATION_VERIFIED_v1.json')
    texture = read(texture_ref)
    assert original['passed'] and texture['passed'] and texture['full_driver_prepared']
    expected = {}
    for row in original['regions']:
        ident = row['initial_region']
        assert ident not in expected
        expected[ident] = dict(initial_region=ident, preparation=row['preparation'],
            native_bbox=row['native_bbox'], owned_cells=row['owned_cells'], cohort='original')
    for row in texture['regions']:
        ident = row['initial_region']
        assert ident not in expected and row['passed'] and not row['failed_checks']
        expected[ident] = dict(initial_region=ident, preparation=row['control'],
            native_bbox=row['native_bbox'], owned_cells=row['owned_cells'], cohort='additional_texture')
    assert len(expected) == 126
    support = read(membership_proof['inputs']['fit_support'])
    native_shape = support['native_shape']
    proof_ref = ref(latest_proof)
    batches = []
    complete = {}
    visited = set()
    current_ref = proof_ref
    while current_ref:
        assert current_ref['sha256'] not in visited, 'Return batch cycle'
        visited.add(current_ref['sha256'])
        proof = read(current_ref)
        assert proof['passed'] and proof['raw_native_returns_verified'] and all(proof['checks'].values())
        candidate_ref = proof['inputs']['candidate']
        candidate = read(candidate_ref)
        assert candidate['passed'] and all(candidate['checks'].values())
        verified = {r['initial_region']: r for r in proof['regions']}
        assert len(verified) == len(proof['regions']) == len(candidate['regions'])
        count = 0
        for row in candidate['regions']:
            ident = row['initial_region']
            assert ident in expected and ident not in complete
            check = verified[ident]
            assert check['passed'] and all(check['checks'].values())
            assert check['control'] == row['control'] and check['payload'] == row['payload']
            control = read(row['control'])
            assert control['passed'] and control['raw_native_return_complete'] and all(control['checks'].values())
            assert control['initial_region'] == ident and control['payload'] == row['payload']
            assert control['inputs']['preparation'] == expected[ident]['preparation']
            assert control['native_bbox'] == expected[ident]['native_bbox']
            assert control['native_owned_cells'] == expected[ident]['owned_cells'] == row['native_owned_cells'] == check['owned_cells']
            complete[ident] = dict(native_return=row['control'], payload=row['payload'],
                verification=current_ref, batch=candidate_ref)
            count += row['native_owned_cells']
        assert count == candidate['native_owned_cells'] == proof['native_owned_cells']
        batches.append(dict(candidate=candidate_ref, verification=current_ref, regions=len(verified), owned_cells=count))
        current_ref = candidate['inputs'].get('previous_returns_verified')
        previous = candidate['inputs'].get('previous_returns')
        assert bool(current_ref) == bool(previous)
        if current_ref:
            assert read(current_ref)['inputs']['candidate'] == previous
    missing = sorted(set(expected)-set(complete))
    if len(complete) == 122:
        assert missing == [4, 12, 121, 143]
    for ident, row in expected.items():
        row['native_return_complete'] = ident in complete
        if ident in complete:
            row.update(complete[ident])
    total = sum(r['owned_cells'] for r in expected.values())
    ready = sum(expected[k]['owned_cells'] for k in complete)
    return dict(schema='carrand-native-assembly-plan-v1',
        written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        passed=True, assembly_admissible=not missing, metadata_only=True,
        inputs=dict(original_preparations=original_ref, original_preparations_verified=membership_ref,
            additional_preparations_verified=texture_ref, latest_returns_verified=proof_ref),
        native_shape=native_shape, expected_regions=len(expected), complete_regions=len(complete),
        expected_owned_cells=total, completed_owned_cells=ready, pending_owned_cells=total-ready,
        missing_native_return_regions=missing, northern_region_alias=4,
        regions=[expected[k] for k in sorted(expected)], verified_batches=batches,
        sparse_output=dict(fields={'native_index':'int64', 'initial_growth_region':'int16', 'raw_native_m':'float32'},
            uncompressed_data_bytes=total*14, semantics='Only original owned cells, globally sorted with no duplicates. Fixed and unowned context stays in preserved source/preparation arrays.'),
        required_gates=[
            'Every required region has a full terminal schedule and independently verified native return.',
            'Every original prepared owner appears exactly once; no protected cell is owned.',
            'Values match the saved original float32 native returns exactly; no interpolation or fitting during assembly.',
            'All source/preparation/output references match hashes and lengths inside the bounded worker.',
            'A fresh verifier independently checks complete sparse assembly before any whole fitting.',
        ],
        whole_native_assembly_complete=False, whole_fits_complete=False, terrain_complete=False,
        scope='Metadata inventory and execution gate, not a numerical assembly or new terrain proof. Missing larger regions remain explicit. The 122/126 regional count is not an area or project completion percentage.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--latest-proof', default=E+'carrand_texture_native_returns_verified_v1.work/CARRAND_NATIVE_RETURNS_VERIFIED_v4.json')
    parser.add_argument('--output', default=E+'carrand_native_assembly_plan_v1.json')
    args = parser.parse_args()
    result = build(args.latest_proof)
    save(args.output, result)
    print(json.dumps({k: result[k] for k in ('assembly_admissible', 'expected_regions', 'complete_regions',
        'expected_owned_cells', 'completed_owned_cells', 'pending_owned_cells', 'missing_native_return_regions', 'sparse_output')}))
