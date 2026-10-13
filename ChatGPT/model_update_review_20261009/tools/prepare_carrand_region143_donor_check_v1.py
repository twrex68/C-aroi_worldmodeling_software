"""Prepare the independent donor proof under policy v4."""
from prepare_carrand_region143_context_v3 import read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    r,rr=passed('carrand_fit_region_143_donors_v1')
    name='carrand_fit_region_143_donors_verified_v1';module='verify_carrand_region143_donors_v1'
    cfg=read(P+'carrand_fit_region_143_donors_v1.json')
    cfg['inputs']['donors']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='donors',receipt=rr,control=r['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources[T+module+'.py']=ref(T+module+'.py');deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
