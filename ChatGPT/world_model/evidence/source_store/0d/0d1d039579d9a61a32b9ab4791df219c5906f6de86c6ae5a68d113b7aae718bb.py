"""Bind all240 native group receipts for full-coverage verification."""
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    plan, plan_receipt = passed('carrand_full_native_plan_verified_v1')
    last, last_receipt = passed('carrand_full_native_group_240_verified_v2')
    base = read(P + 'carrand_full_native_group_240_verified_v2.json')
    stem = 'carrand_full_native_rollout_verified_v1'
    module = 'verify_carrand_full_native_rollout_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_full_native_rollout_verified_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    groups = []
    for number in range(1, 241):
        stem_group = f'carrand_full_native_group_{number:03d}'
        producer, producer_receipt = passed(stem_group + '_v1')
        version = 1 if number <= 52 else 2
        verifier, verifier_receipt = passed(stem_group + f'_verified_v{version}')
        groups.append(dict(producer_receipt=producer_receipt,
                           verifier_receipt=verifier_receipt,
                           producer_control=producer['result']['control'],
                           verifier_control=verifier['result']['control']))
    cfg = dict(worker_api='profile', groups=groups,
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    plan=base['inputs']['plan'],
                    plan_verified=plan['result']['control'],
                    last_verified=last['result']['control'],
                    catalogue102=base['inputs']['catalogue102'],
                    provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='native_tile_plan', receipt=plan_receipt,
                                control=plan['result']['control']),
                           dict(stage='last_native_group', receipt=last_receipt,
                                control=last['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-full-native-rollout-verified-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', groups=len(groups), tiles=1920))


if __name__ == '__main__':
    main()
