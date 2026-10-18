"""Bind the full-native interval and group coverage proof."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    group, receipt = passed('carrand_full_native_group_001_v1')
    base = read(P + 'carrand_full_native_group_001_v1.json')
    stem = 'carrand_full_native_plan_verified_v1'
    module = 'verify_carrand_full_native_plan_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_full_native_plan_verified_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        plan=base['inputs']['plan'],
        group_001=group['result']['control'],
        catalogue102=base['inputs']['catalogue102'],
        provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='first_native_group', receipt=receipt,
                                control=group['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-full-native-plan-verified-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', tiles=1920))


if __name__ == '__main__':
    main()
