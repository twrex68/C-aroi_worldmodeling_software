"""Bind all smaller-region working-grid stages to their actual prepared arrays."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy

STAGES=('start','k','d','u','acc','rounding','verify')
MODULES=dict(start='build_carrand_fit_region_fine_start_v4',rounding='verify_carrand_fit_region_return_rounding_v2',verify='verify_carrand_fit_region_fine_grid_v5')


def setup():
    source=(ROOT/T/'verify_carrand_fit_region_fine_grid_v4.py').read_text(encoding='utf-8')
    first="    old=load_json(bound(cfg['inputs']['failed_fine_start']))"
    last="    checks['all_four_parameters_present']"
    lo=source.index(first);hi=source.index(last,lo)
    source=source[:lo]+source[hi:]
    before="        assert receipt['result']['control'] == pair['control'] and not receipt['changed']"
    after="""        assert receipt['result']['control'] == pair['batch_control'] and not receipt['changed']
        batch=load_json(bound(pair['batch_control']))
        assert batch['passed'] and all(batch['checks'].values())
        matches=[r for r in batch['regions'] if r['initial_region']==prep['initial_region']]
        assert len(matches)==1 and matches[0]['control']==pair['control'] and matches[0]['passed']
        assert batch['inputs']['fine_start_batch']==cfg['inputs']['fine_start_batch']
        assert batch['stage']==doc['field'].lower()
"""
    assert source.count(before)==1;source=source.replace(before,after)
    source=source.replace('CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v4','CARRAND_FIT_REGION_FINE_GRID_VERIFIED_v5')
    ast.parse(source)
    with (ROOT/T/'verify_carrand_fit_region_fine_grid_v5.py').open('x',encoding='utf-8') as f:f.write(source)


def prepare(stage):
    cfg=read(P+'carrand_remaining_geometry_v1.json')
    cfg['stage']=stage;module=MODULES.get(stage,'build_carrand_fit_region_fine_parameters_v1')
    cfg['region_worker_module']=module;cfg['region_worker']=ref(T+module+'.py')
    jobs=[('geometry_batch','carrand_remaining_geometry_v1'),('dry_outlet_proof','saral_driver_dry_outlets_verified_v1')]
    if stage!='start':jobs.append(('fine_start_batch','carrand_remaining_fine_start_v1'))
    if stage=='verify':jobs.append(('return_rounding_batch','carrand_remaining_fine_rounding_v1'))
    for key,stem in jobs:
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    if stage=='verify':
        cfg['parameters']=[]
        for field in ('k','d','u','acc'):
            r,rr=passed('carrand_remaining_fine_'+field+'_v1')
            cfg['parameters'].append(dict(receipt=rr,control=r['result']['control']))
            cfg['execution']['prerequisites'].append(dict(stage='fine_'+field,receipt=rr,control=r['result']['control']))
    cfg['worker_module']='run_carrand_remaining_fine_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    inherited=read(P+'carrand_fit_region_121_fine_verified_v3.json')
    for r in read(inherited['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r,r['path']
        sources[r['path']]=r
    for name in (module+'.py','run_carrand_remaining_fine_v1.py','prepare_carrand_remaining_fine_v1.py'):
        sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_remaining_fine_'+stage+'_v1';save(P+stem+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=('setup',*STAGES));stage=parser.parse_args().stage
    setup() if stage=='setup' else prepare(stage)
