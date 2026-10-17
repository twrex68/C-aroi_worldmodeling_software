"""Admit sparse raw whole-fit support only after both independent source proofs."""
import argparse

from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('build', 'verify'))
    args = parser.parse_args()
    owned_receipt, owned_receipt_ref = passed('carrand_complete_owned_native_v1')
    owned_proof_receipt, owned_proof_ref = passed('carrand_complete_owned_native_v1_verified')
    unowned_receipt, unowned_receipt_ref = passed('carrand_unowned_raw_context_candidate_v1')
    unowned_proof_receipt, unowned_proof_ref = passed('carrand_unowned_raw_context_verified_v1')
    owned_ref = owned_receipt['result']['control']
    owned_proof = owned_proof_receipt['result']['control']
    unowned_ref = unowned_receipt['result']['control']
    unowned_proof = unowned_proof_receipt['result']['control']
    assert read(owned_ref['path'])['raw_owned_assembly_complete']
    assert read(owned_proof['path'])['raw_owned_assembly_verified']
    assert read(owned_proof['path'])['inputs']['candidate'] == owned_ref
    assert read(unowned_ref['path'])['unowned_raw_complete']
    assert read(unowned_proof['path'])['unowned_raw_complete']
    assert read(unowned_proof['path'])['inputs']['candidate'] == unowned_ref
    postfit = ref(E + 'carrand_postfit_context_v6.work/CARRAND_POSTFIT_CONTEXT_v1.json')
    postfit_proof = ref(E + 'carrand_postfit_context_verified_v6.work/CARRAND_POSTFIT_CONTEXT_VERIFIED_v1.json')
    assert read(postfit_proof['path'])['inputs']['candidate'] == postfit
    assert read(postfit['path'])['owned_cells'] == 7098556
    base = read(P + 'carrand_texture_native_returns_v1.json')
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        owned_raw=owned_ref, owned_raw_verified=owned_proof,
        unowned_raw=unowned_ref, unowned_raw_verified=unowned_proof,
        postfit_context=postfit, postfit_verified=postfit_proof),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='owned_raw_verified', receipt=owned_proof_ref, control=owned_proof),
                dict(stage='unowned_raw_verified', receipt=unowned_proof_ref, control=unowned_proof)]))
    module = 'assemble_carrand_fit_raw_support_v1'
    stem = 'carrand_fit_raw_support_v1'
    if args.stage == 'verify':
        candidate_receipt, candidate_ref = passed(stem)
        cfg['inputs']['candidate'] = candidate_receipt['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='sparse_raw_candidate',
            receipt=candidate_ref, control=candidate_receipt['result']['control']))
        module = 'verify_carrand_fit_raw_support_v1'
        stem += '_verified'
    cfg.update(worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-fit-raw-support-v1')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('assemble_carrand_fit_raw_support_v1',
                 'verify_carrand_fit_raw_support_v1',
                 'prepare_carrand_fit_raw_support_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[key] for key in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + stem + '_dependencies.json')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', stage=args.stage,
               owned_cells=7098556, unowned_cells=5280702))


if __name__ == '__main__':
    main()
