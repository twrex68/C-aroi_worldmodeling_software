"""Bind the type-3 group-label correction to old and new immutable controls."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_type3_owner25_label_fix_v1'
    module='verify_carrand_type3_owner25_label_fix_v1'
    old,old_receipt=passed('carrand_type3_owner25_growth_v1')
    new,new_receipt=passed('carrand_type3_owner25_growth_v2')
    pilot,pilot_receipt=passed('carrand_type3_owner25_pilot_v1')
    base=read(P+'carrand_type3_owner25_growth_v2.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_type3_owner25_label_fix_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(
        runtime_probe=base['inputs']['runtime_probe'],
        old_pre_growth=old['result']['control'],
        new_pre_growth=new['result']['control'],
        completed_pilot=pilot['result']['control'],
        global_groups=base['inputs']['global_groups'],
        provenance_dependencies=ref(P+stem+'_dependencies.json')),
        execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
                       policy=base['execution']['policy'],prerequisites=[
                           dict(stage='original_pre_growth',receipt=old_receipt,control=old['result']['control']),
                           dict(stage='corrected_pre_growth',receipt=new_receipt,control=new['result']['control']),
                           dict(stage='completed_numerical_pilot',receipt=pilot_receipt,control=pilot['result']['control'])]),
        worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-type3-owner25-provenance-label-fix-v1')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
