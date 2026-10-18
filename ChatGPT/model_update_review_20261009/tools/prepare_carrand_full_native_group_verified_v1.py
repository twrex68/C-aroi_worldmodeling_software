"""Bind independent verification for one saved native group."""
import argparse
from prepare_carrand_region143_context_v3 import P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--group', type=int, required=True)
    args = parser.parse_args()
    group, receipt = passed(f'carrand_full_native_group_{args.group:03d}_v1')
    plan, plan_receipt = passed('carrand_full_native_plan_verified_v1')
    base = read(P + f'carrand_full_native_group_{args.group:03d}_v1.json')
    stem = f'carrand_full_native_group_{args.group:03d}_verified_v1'
    module = 'verify_carrand_full_native_group_v1'
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in (module, 'prepare_carrand_full_native_group_verified_v1'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[name] for name in sorted(sources)]
    save(P + stem + '_dependencies.json', deps)
    cfg = dict(worker_api='profile', group_number=args.group,
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    plan=base['inputs']['plan'],
                    group_control=group['result']['control'],
                    plan_verified=plan['result']['control'],
                    catalogue102=base['inputs']['catalogue102'],
                    provenance_dependencies=ref(P + stem + '_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[
                           dict(stage='native_group', receipt=receipt,
                                control=group['result']['control']),
                           dict(stage='tile_plan_verified', receipt=plan_receipt,
                                control=plan['result']['control'])]),
        worker_module=module, worker_source=ref(T + module + '.py'),
        algorithm_signature='carrand-full-native-group-verified-v1')
    validate_policy(cfg)
    save(P + stem + '.json', cfg)
    print(dict(report=E + stem + '.json', group=args.group))


if __name__ == '__main__':
    main()
