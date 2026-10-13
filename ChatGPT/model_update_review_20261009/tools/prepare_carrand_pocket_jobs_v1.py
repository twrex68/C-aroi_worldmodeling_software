"""Versioned policy-v4 profiles for the Carrand pocket carry repair."""
import argparse
from prepare_carrand_region143_context_v3 import read,ref,save,passed,P,E,T
from launch_carrand_scoped_worker_v5 import validate_policy


def prepare(stage):
    assert stage=='survey'
    name='carrand_pocket_support_v1';module='inspect_carrand_pocket_support_v1'
    cfg=read(P+'carrand_region143_context_lake_gaps_v2.json')
    cfg['execution']['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    cfg['inputs'].update(pocket_assignment=ref(E+'carrand_reaches_v3.work/CARRAND_NORTHERN_REACHES_v1.json'),
        accepted_bed=ref(E+'carrand_named_lake_bed_carrand_v3.work/CARRAND_CARRAND_BED_v3.json'))
    diagnostic,dr=passed('carrand_region143_context_lake_gaps_v2')
    cfg['execution']['prerequisites'].append(dict(stage='located_gap',receipt=dr,control=diagnostic['result']['control']))
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','inspect_carrand_context_lake_gap_v2.py','launch_carrand_scoped_worker_v5.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg)
    print(E+name+'.json')


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['survey']);args=ap.parse_args();prepare(args.stage)
