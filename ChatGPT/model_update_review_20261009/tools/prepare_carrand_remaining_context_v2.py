"""Complete driver context plans and exports for separately owned small regions."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from prepare_carrand_region121_donors_v1 import derive
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    derive('inspect_carrand_fit_region_preparation_v1.py','inspect_carrand_fit_region_preparation_v3.py',[
        ("id=f'fit_context_{len(tiles):03d}',bbox=bb", "id=f\"fit_context_{source['initial_region']:03d}_{len(tiles):03d}\",initial_region=source['initial_region'],bbox=bb"),
        ("'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v1.npz'", "'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v3.npz'"),
        ("'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v1.json'", "'CARRAND_FIT_REGION_PREPARATION_SUPPORT_v3.json'")])


def prepare(stage,part):
    base='carrand_fit_region_012_preparation_support_v1' if stage=='support' else 'carrand_remaining_source_part_01_v1'
    cfg=read(P+base+'.json');cfg['execution']['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    r,rr=passed('carrand_remaining_numeric_sources_verified_v1');cfg['inputs']['complete_sources']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='remaining_numeric_sources',receipt=rr,control=r['result']['control']))
    cfg['inputs']['driver']=ref('ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py')
    if stage=='support':
        module='inspect_carrand_remaining_preparation_v1';name='carrand_remaining_preparation_support_v1'
        cfg['region_worker']=ref(T+'inspect_carrand_fit_region_preparation_v3.py')
        cfg['inputs'].pop('regional_source',None)
    else:
        r,rr=passed('carrand_remaining_context_batches_v1');cfg['inputs']['plan']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='remaining_context_plan',receipt=rr,control=r['result']['control']))
        cfg['part']=part;module='export_carrand_preparation_context_v4';name='carrand_remaining_context_part_%02d_v1'%part
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for path in [cfg['inputs']['driver']['path']]+[T+n for n in (module+'.py','inspect_carrand_fit_region_preparation_v3.py','prepare_carrand_remaining_context_v2.py')]:sources[path]=ref(path)
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','support','part']);p.add_argument('--part',type=int);a=p.parse_args()
    setup() if a.stage=='setup' else prepare(a.stage,a.part)
