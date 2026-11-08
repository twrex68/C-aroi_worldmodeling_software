"""Bind complete 126-region raw ownership assembly to terminal return proof.

Run only after the four principal terminal native returns and their independent
proofs have been published. This preparer opens metadata only; the bounded
worker performs the actual array assembly and a separate worker verifies it.
"""
import argparse

from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stage', choices=('build', 'verify'))
    ap.add_argument('--latest-proof-stem', required=True)
    ap.add_argument('--plan', default=E + 'carrand_native_assembly_plan_v2.json')
    ap.add_argument('--stem', default='carrand_complete_owned_native_v1')
    a = ap.parse_args()
    for token in (a.latest_proof_stem, a.stem):
        assert token.replace('_', '').isalnum()
    proof_receipt, proof_ref = passed(a.latest_proof_stem)
    proof_control = proof_receipt['result']['control']
    proof = read(proof_control['path'])
    assert proof['passed'] and proof['raw_native_returns_verified']
    plan_ref = ref(a.plan)
    plan = read(plan_ref['path'])
    assert plan['passed'] and plan['assembly_admissible']
    assert plan['complete_regions'] == plan['expected_regions'] == 126
    assert plan['completed_owned_cells'] == plan['expected_owned_cells'] == 7098556
    assert not plan['missing_native_return_regions']
    assert plan['inputs']['latest_returns_verified'] == proof_control
    base = read(P + 'carrand_texture_native_returns_v1.json')
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        assembly_plan=plan_ref, terminal_returns_verified=proof_control),
        execution=dict(scope_id=base['execution']['scope_id'],
                       phase='policy-check', policy=base['execution']['policy'],
                       prerequisites=[dict(stage='all_terminal_returns',
                                           receipt=proof_ref, control=proof_control)]))
    module = 'assemble_carrand_owned_native_v1'
    stem = a.stem
    if a.stage == 'verify':
        candidate_receipt, candidate_ref = passed(a.stem)
        cfg['inputs']['candidate'] = candidate_receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(
            stage='candidate_assembly', receipt=candidate_ref,
            control=candidate_receipt['result']['control']))
        module = 'verify_carrand_owned_native_v1'
        stem += '_verified'
    cfg.update(worker_module=module, worker_source=ref(T + module + '.py'))
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('assemble_carrand_owned_native_v1',
                 'verify_carrand_owned_native_v1',
                 'plan_carrand_native_assembly_v1',
                 'prepare_carrand_complete_native_assembly_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[key] for key in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + stem + '_dependencies.json')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json',
               regions=plan['complete_regions'],
               owned_cells=plan['completed_owned_cells'],
               stage=a.stage))


if __name__ == '__main__':
    main()
