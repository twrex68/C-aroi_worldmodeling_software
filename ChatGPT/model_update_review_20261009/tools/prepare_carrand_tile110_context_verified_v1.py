"""Scope independent tile-source comparison under the accepted policy."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem = 'carrand_tile110_context_verified_v1'
    module = 'verify_carrand_tile110_context_v1'
    tile, tile_receipt = passed('carrand_tile110_context_v1')
    base = read(P + 'carrand_full_native_tile_pilot_v1.json')
    previous = read(P + 'carrand_tile110_context_v1.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_tile110_context_verified_v1', 'map_carrand_initial_driver_tiles_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs={**base['inputs'],
                    'tile_context': tile['result']['control'],
                    'final_domain_control': previous['inputs']['final_domain_control'],
                    'driver_source': previous['inputs']['driver_source'],
                    'provenance_dependencies': ref(P + stem + '_dependencies.json')},
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=previous['execution']['policy'], prerequisites=[
                           dict(stage='retained_current_tile_context', receipt=tile_receipt,
                                control=tile['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-tile110-context-independent-verification-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()
