"""Bind the existing geometry measurement to actual Region 143 preparation."""
from prepare_carrand_region143_context_v3 import read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    r,rr=passed('carrand_fit_region_143_preparation_verified_v2')
    cfg=read(P+'carrand_fit_region_012_geometry_v1.json');cfg['inputs']['preparation']=r['result']['control']
    cfg['execution']=read(P+'carrand_fit_region_143_preparation_verified_v2.json')['execution']
    cfg['execution']['prerequisites'].append(dict(stage='actual_region_preparation',receipt=rr,control=r['result']['control']))
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    sources[T+'launch_carrand_scoped_worker_v5.py']=ref(T+'launch_carrand_scoped_worker_v5.py');deps['sources']=[sources[k] for k in sorted(sources)]
    name='carrand_fit_region_143_geometry_v1';save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':main()
