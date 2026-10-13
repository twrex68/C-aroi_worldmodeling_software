"""Bind saved saddles, certified donors and original noise to D47 preparation."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,read,ref,save,passed,P,E,T
from prepare_carrand_region143_noise_v2 import NAMES
from launch_carrand_scoped_worker_v5 import validate_policy


def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['1','2','verify']);args=ap.parse_args()
    checking=args.stage=='verify'
    key='verified' if checking else 'part_'+args.stage
    cfg=read(P+'carrand_fit_region_012_preparation_'+key+'_v1.json')
    context=read(P+'carrand_fit_region_143_donors_verified_v1.json')
    cfg['inputs'].update(context['inputs']);cfg['parts']=context['parts'];cfg['execution']=context['execution']
    cfg['inputs'].pop('water_donors',None)
    r,rr=passed('carrand_fit_region_143_donors_verified_v1');cfg['inputs']['donors_verified']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='complete_nonlocal_operands',receipt=rr,control=r['result']['control']))
    cfg['noises']={}
    for name in NAMES:
        r,rr=passed('carrand_fit_region_143_noise_'+name+'_v2');cfg['noises'][name]=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='noise_'+name,receipt=rr,control=r['result']['control']))
    if args.stage=='2' or checking:
        r,rr=passed('carrand_fit_region_143_preparation_part_1_v2');cfg['inputs']['primary']=r['result']['control'];cfg['inputs']['primary_receipt']=rr
    if checking:
        r,rr=passed('carrand_fit_region_143_preparation_part_2_v2');cfg['inputs']['secondary']=r['result']['control'];cfg['inputs']['secondary_receipt']=rr
    else:cfg['part']=int(args.stage)
    module='verify_carrand_fit_region_preparation_v2' if checking else 'build_carrand_fit_region_preparation_v2'
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    # Merge the inherited setup dependencies and the newer context dependencies.
    old=read(P+'carrand_fit_region_012_preparation_'+key+'_v1.json')
    sources={}
    for deps in (read(old['inputs']['provenance_dependencies']['path']),read(context['inputs']['provenance_dependencies']['path'])):
        sources.update({r['path']:r for r in deps['sources']})
    for name in (module+'.py','carrand_fit_region_native_preparation_v2.py','carrand_held_saddles_v1.py'):
        ast.parse((ROOT/T/name).read_text(encoding='utf-8-sig'));sources[T+name]=ref(T+name)
    deps['sources']=[sources[k] for k in sorted(sources)]
    stem='carrand_fit_region_143_preparation_'+key+'_v2'
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')


if __name__=='__main__':main()
