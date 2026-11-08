"""Bind independent signed-journal and rows-up native-output verification."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_owner25_pilot_verified_v1'
    module='verify_carrand_type3_owner_growth_v1'
    pilot,pilot_receipt=passed('carrand_type3_owner25_pilot_v1')
    prep,prep_receipt=passed('carrand_type3_owner25_growth_v1')
    base=read(P+'carrand_type3_owner25_pilot_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_type3_owner25_pilot_verified_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',selection=dict(tile_id=25,group_ids=[199]),inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        pilot=pilot['result']['control'],
        pre_growth=prep['result']['control'],
        resource_preflight=base['inputs']['resource_preflight'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='numerical_pilot',receipt=pilot_receipt,
                                control=pilot['result']['control']),
                           dict(stage='certified_pre_growth',receipt=prep_receipt,
                                control=prep['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-v48-generic-type3-owner-growth-check-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()

