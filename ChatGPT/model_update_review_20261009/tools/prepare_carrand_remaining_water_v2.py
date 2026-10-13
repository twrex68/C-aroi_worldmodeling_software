"""Diagnosed support correction: widen only Region115 and reuse104/106."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def setup():
    source=(ROOT/T/'complete_carrand_fit_region_water_donors_v3.py').read_text(encoding='utf-8')
    assert source.count('assert pad == 384')==1
    source=source.replace('assert pad == 384','assert pad == 448').replace('CARRAND_FIT_REGION_WATER_DONORS_v3','CARRAND_FIT_REGION_WATER_DONORS_v4')
    with (ROOT/T/'complete_carrand_fit_region_water_donors_v4.py').open('x',encoding='utf-8') as f:f.write(source)


def prepare(stage):
    cfg=read(P+'carrand_remaining_water_donors_v1.json')
    old=read(E+'carrand_remaining_water_donors_v1.json')
    assert not old['passed'] and old['exit_code']==0 and not old['changed'] and old['accounting']['active_processes']==0
    doc=read(old['result']['control']['path'])
    assert [(r['initial_region'],r['passed']) for r in doc['regions']]==[(104,True),(106,True),(115,False)]
    failed=read(doc['regions'][2]['control']['path'])
    assert failed['unproven_cells']==222 and failed['minimum_donor_clearance_px']>-16
    cfg['inputs']['previous_attempt']=ref(E+'carrand_remaining_water_donors_v1.json')
    cfg['inputs']['previous_completion']=old['result']['control']
    cfg['search_padding_px']=448;cfg['verification']=stage=='verify'
    if stage=='verify':
        r,rr=passed('carrand_remaining_water_donors_v2');cfg['inputs']['water_completion']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='complete_water_dependencies',receipt=rr,control=r['result']['control']))
    module='run_carrand_remaining_water_v2';cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for name in ('prepare_carrand_remaining_water_v2.py',module+'.py','complete_carrand_fit_region_water_donors_v4.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_remaining_water_'+('verified' if stage=='verify' else 'donors')+'_v2'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['setup','build','verify']);a=p.parse_args()
    setup() if a.stage=='setup' else prepare(a.stage)
