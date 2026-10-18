"""Bind the independent growth-journal verification job."""
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    stem='carrand_final_tile106_pilot_verified_v2'
    module='verify_carrand_final_tile106_pilot_v2'
    pilot,pilot_receipt=passed('carrand_final_tile106_pilot_v1')
    prep,prep_receipt=passed('carrand_final_tile106_growth_v1')
    source,source_receipt=passed('carrand_final_tile106_context_v1')
    base=read(P+'carrand_final_tile106_pilot_v1.json')
    deps=read(base['inputs']['provenance_dependencies']['path'])
    sources={row['path']:row for row in deps['sources']}
    for name in (module,'prepare_carrand_final_tile106_pilot_verified_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[name] for name in sorted(sources)]
    save(P+stem+'_dependencies.json',deps)
    cfg=dict(worker_api='profile',inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
          pilot=pilot['result']['control'],pre_growth=prep['result']['control'],
          tile_context=source['result']['control'],
          provenance_dependencies=ref(P+stem+'_dependencies.json')),
          execution=dict(scope_id=base['execution']['scope_id'],phase='policy-check',
            policy=base['execution']['policy'],prerequisites=[
                dict(stage='numerical_pilot',receipt=pilot_receipt,
                     control=pilot['result']['control']),
                dict(stage='certified_pre_growth',receipt=prep_receipt,
                     control=prep['result']['control'])]),
          worker_module=module,worker_source=ref(T+module+'.py'),
          algorithm_signature='carrand-v48-tile106-independent-growth-check-v2')
    validate_policy(cfg)
    save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json'))


if __name__=='__main__':main()
