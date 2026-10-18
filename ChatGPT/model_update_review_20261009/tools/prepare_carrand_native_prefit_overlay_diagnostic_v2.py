"""Bind the cast-aware tile diagnostic without replacing v1 evidence."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    full, full_receipt = passed('carrand_full_native_rollout_verified_v1')
    raw, raw_receipt = passed('carrand_fit_raw_support_v1')
    prefit, prefit_receipt = passed('carrand_fit_prefit_support_v1')
    group, group_receipt = passed('carrand_full_native_group_067_v1')
    group_control = read(group['result']['control']['path'])
    tile = next(row for row in group_control['tiles'] if row['tile_id'] == 'tile_08_20')
    stem = 'carrand_native_prefit_overlay_diagnostic_v2'
    module = 'diagnose_carrand_native_prefit_overlay_v2'
    base = read(P + 'carrand_full_native_rollout_verified_v1.json')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('diagnose_carrand_native_prefit_overlay_v1', module,
                 'prepare_carrand_native_prefit_overlay_diagnostic_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile',
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    full_native_control=full['result']['control'],
                    raw_control=raw['result']['control'],
                    prefit_control=prefit['result']['control'],
                    tile=tile['payload'],
                    group_control=group['result']['control'],
                    failed_v1=ref(E + 'carrand_native_prefit_overlay_diagnostic_v1.json'),
                    provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='full_native_source', receipt=full_receipt,
                                control=full['result']['control']),
                           dict(stage='sparse_raw', receipt=raw_receipt,
                                control=raw['result']['control']),
                           dict(stage='sparse_prefit', receipt=prefit_receipt,
                                control=prefit['result']['control']),
                           dict(stage='native_tile', receipt=group_receipt,
                                control=group['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-native-prefit-overlay-diagnostic-v2')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', tile=tile['tile_id']))


if __name__ == '__main__':
    main()
