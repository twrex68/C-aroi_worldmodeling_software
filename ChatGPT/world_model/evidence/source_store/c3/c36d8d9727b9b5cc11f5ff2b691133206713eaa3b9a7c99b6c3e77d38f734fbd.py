"""Scope independent current-source verification of tile28's halo."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem = 'carrand_tile28_halo_verified_v2'
    module = 'verify_carrand_tile28_halo_v2'
    halo, halo_receipt = passed('carrand_tile28_halo_v2')
    base = read(P + 'carrand_full_native_tile_pilot_v1.json')
    previous = read(P + 'carrand_tile28_halo_v2.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']:row for row in deps['sources']}
    for name in (module, 'prepare_carrand_tile28_halo_verified_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs={**base['inputs'],
        'halo_context': halo['result']['control'],
        'final_domain_control': previous['inputs']['final_domain_control'],
        'provenance_dependencies': ref(P + stem + '_dependencies.json')},
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=previous['execution']['policy'], prerequisites=[
                           dict(stage='retained_tile28_halo', receipt=halo_receipt,
                                control=halo['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-tile28-halo-independent-verification-v2')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json'))


if __name__ == '__main__':
    main()
