"""Bind exact unowned sparse pre-fit starts and ceilings to bounded execution."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    base = read(P + 'carrand_fit_raw_support_v1.json')
    raw = read(base['inputs']['unowned_raw']['path'])
    assert raw['passed'] and raw['unowned_raw_complete']
    height_ref = raw['inputs']['unowned_heights']
    height_proof = raw['inputs']['unowned_heights_verified']
    saddle_ref = raw['inputs']['source_post_saddle']
    saddle_proof = ref(E + 'carrand_uncovered_postsaddle_v1_verified.work/CARRAND_UNCOVERED_POSTSADDLE_VERIFIED_v1.json')
    assert read(height_proof['path'])['passed']
    assert read(saddle_proof['path'])['passed']
    raw_proof_receipt, raw_proof_ref = passed('carrand_unowned_raw_context_verified_v1')
    assert raw_proof_receipt['result']['control'] == base['inputs']['unowned_raw_verified']
    module = 'assemble_carrand_unowned_prefit_zs_ceil_v1'
    stem = 'carrand_unowned_prefit_zs_ceil_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_unowned_prefit_zs_ceil_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        unowned_heights=height_ref, unowned_heights_verified=height_proof,
        uncovered_postsaddle=saddle_ref,
        uncovered_postsaddle_verified=saddle_proof,
        unowned_raw=base['inputs']['unowned_raw'],
        unowned_raw_verified=base['inputs']['unowned_raw_verified'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
            policy=base['execution']['policy'], prerequisites=[
                dict(stage='unowned_raw_verified', receipt=raw_proof_ref,
                     control=base['inputs']['unowned_raw_verified'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-unowned-prefit-zs-ceil-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', unowned_cells=5280702))


if __name__ == '__main__':
    main()
