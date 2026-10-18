"""Bind an eighty-cell native halo around verified type-2 tile28."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem = 'carrand_tile28_halo_v2'
    module = 'export_carrand_tile28_halo_v2'
    tile, tile_receipt = passed('carrand_tile28_context_verified_v1')
    source, source_receipt = passed('carrand_full_native_rollout_verified_v1')
    previous = read(P + 'carrand_tile28_context_v1.json')
    base = read(P + 'carrand_tile28_context_verified_v1.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_tile28_halo_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        full_native_control=source['result']['control'],
        final_domain_control=previous['inputs']['final_domain_control'],
        tile_context=read(E + 'carrand_tile28_context_v1.json')['result']['control'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='verified_tile28_source', receipt=tile_receipt,
                                control=tile['result']['control']),
                           dict(stage='full_native_source', receipt=source_receipt,
                                control=source['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-tile28-current-native-halo-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()

