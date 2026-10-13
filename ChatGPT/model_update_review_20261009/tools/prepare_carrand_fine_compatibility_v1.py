"""Bind the old active-floor pilot to the updated fine-grid helpers."""
from prepare_carrand_region143_context_v3 import read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    cfg=read(P+'carrand_fit_region_012_fine_start_v1.json')
    for key,stem in [('prior_fine_start','carrand_fit_region_012_fine_start_v1'),('prior_rounding','carrand_fit_region_012_return_rounding_v1')]:
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    cfg['execution']['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    module='verify_carrand_fine_compatibility_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','build_carrand_fit_region_fine_start_v2.py','verify_carrand_fit_region_return_rounding_v2.py','carrand_fit_region_native_source_v2.py','launch_carrand_scoped_worker_v5.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    name='carrand_fine_helpers_compatibility_v1';save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
