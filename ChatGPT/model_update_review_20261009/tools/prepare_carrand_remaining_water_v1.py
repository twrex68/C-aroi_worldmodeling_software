"""Extend only the water dependency search for the three incomplete contexts."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    text=(ROOT/T/'complete_carrand_fit_region_water_donors_v2.py').read_text(encoding='utf-8')
    pairs=(('from carrand_saral_terrain_reader_v13 import','from carrand_saral_terrain_reader_v14 import'),
        ("wet = v['kind'] == 1; isl = v['kind'] == 2", "wet = v['kind'] == 1; isl = (v['kind'] == 2) | (v['bank_core'] & (v['bank_contributors'] > 0))"),
        ('actual_islands_remain_dry=island_dry','actual_islands_and_inner_banks_remain_dry=island_dry'),
        ('CARRAND_FIT_REGION_WATER_DONORS_v2','CARRAND_FIT_REGION_WATER_DONORS_v3'))
    for before,after in pairs:
        assert before in text
        text=text.replace(before,after)
    ast.parse(text)
    with (ROOT/T/'complete_carrand_fit_region_water_donors_v3.py').open('x',encoding='utf-8') as f:f.write(text)


def prepare(stage):
    cfg=read(P+'carrand_remaining_context_survey_v1.json')
    r,rr=passed('carrand_remaining_context_survey_v1');cfg['inputs']['context_survey']=r['result']['control']
    survey=read(r['result']['control']['path'])
    assert [r['initial_region'] for r in survey['unresolved_context_regions']]==[104,106,115]
    assert all(r['failed_checks']==['all_needed_fjord_water_donors_inside_complete_context'] for r in survey['unresolved_context_regions'])
    cfg['subjects']=[r for r in survey['regions'] if not r['context_closure_complete']]
    cfg['search_padding_px']=384
    cfg['execution']['prerequisites'].append(dict(stage='context_survey',receipt=rr,control=r['result']['control']))
    module='run_carrand_remaining_water_v1';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    cfg['verification']=stage=='verify'
    if stage=='verify':
        r,rr=passed('carrand_remaining_water_donors_v1');cfg['inputs']['water_completion']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='water_completion',receipt=rr,control=r['result']['control']))
    names=('prepare_carrand_remaining_water_v1.py','complete_carrand_fit_region_water_donors_v3.py',
        'verify_carrand_small_water_donors_v1.py',module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in names:sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_remaining_water_'+('verified' if stage=='verify' else 'donors')+'_v1'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','build','verify']);a=p.parse_args()
    setup() if a.stage=='setup' else prepare(a.stage)
