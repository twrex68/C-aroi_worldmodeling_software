"""Bind independent arithmetic verification of owned type-2 cells."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem = 'carrand_tile28_growth_verified_v1'
    module = 'verify_carrand_tile28_growth_v1'
    prepared, prepared_receipt = passed('carrand_tile28_growth_v1')
    base = read(P + 'carrand_tile28_growth_v1.json')
    prior = read(P + 'carrand_fit_region_143_preparation_part_1_v2.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']:row for row in deps['sources']}
    for name in (module, 'prepare_carrand_tile28_growth_verified_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        pre_growth=prepared['result']['control'],
        halo_context=base['inputs']['halo_context'],
        halo_noise=base['inputs']['halo_noise'],
        global_groups=prior['inputs']['global_groups'],
        inherited_args=base['inputs']['inherited_args'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='prepared_type2_tile',receipt=prepared_receipt,
                                control=prepared['result']['control'])]),
        worker_module=module,worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-tile28-type2-independent-arithmetic-v1')
    validate_policy(cfg)
    save(P + stem + '.json',cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()
