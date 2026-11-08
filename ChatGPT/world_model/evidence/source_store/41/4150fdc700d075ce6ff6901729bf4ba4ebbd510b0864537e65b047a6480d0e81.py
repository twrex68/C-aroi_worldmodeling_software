"""Bind immutable failed attempt and completed checkpoint for owner-only recovery."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_tile28_pilot_recovery_v2'
    module='recover_carrand_tile28_pilot_v2'
    prepared,prepared_receipt=passed('carrand_tile28_growth_v2')
    tile,tile_receipt=passed('carrand_tile28_context_verified_v1')
    failed=read(E+'carrand_tile28_pilot_v1.json')
    assert not failed['passed']
    base=read(P+'carrand_tile28_pilot_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_tile28_pilot_recovery_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        failed_pilot=ref(E+'carrand_tile28_pilot_v1.json'),
        checkpoint=ref(E+'carrand_tile28_pilot_v1.work/tile_0028.npz'),
        pre_growth=prepared['result']['control'],
        tile_context=read(E+'carrand_tile28_context_v1.json')['result']['control'],
        driver=base['inputs']['driver'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='verified_pre_growth',receipt=prepared_receipt,
                                control=prepared['result']['control']),
                           dict(stage='verified_current_tile',receipt=tile_receipt,
                                control=tile['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-tile28-owner-only-rows-up-recovery-v2')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
