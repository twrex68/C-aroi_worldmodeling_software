"""Stdlib-only profiles for exact nonlocal preparation operands."""
from prepare_carrand_region143_context_v3 import read,ref,save,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    name='carrand_fit_region_143_donors_v1';module='complete_carrand_region143_donors_v1'
    cfg=read(P+'carrand_fit_region_143_context_verified_v1.json')
    prior=read(E+'carrand_fit_region_143_context_verified_v1.json')
    assert not prior['passed'] and prior['accounting']['active_processes']==0 and not prior['changed']
    cfg['inputs']['context_attempt']=prior['result']['control']
    cfg['inputs']['global_groups']=ref(E+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py');cfg['search_padding_px']=384
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources[T+module+'.py']=ref(T+module+'.py');deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
