"""Bind a bounded, provenance-checked Stage C source seam proof."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    prior, prior_receipt = passed('carrand_source_tile_seams_v1')
    base = read(P + 'carrand_source_tile_seams_v1.json')
    module = 'check_carrand_source_tile_seams_v2'
    stem = 'carrand_source_tile_seams_v2'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_source_tile_seams_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        background_profile=base['inputs']['background_profile'],
        source_binding=base['inputs']['source_binding'],
        prior_windows=prior['result']['control'],
        catalogue102=base['inputs']['catalogue102'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='source_tile_seams_v1', receipt=prior_receipt,
                                control=prior['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-source-tile-seams-v2')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', tile_cells=32768))


if __name__ == '__main__':
    main()
