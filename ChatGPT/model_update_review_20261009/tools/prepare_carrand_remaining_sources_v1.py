"""Build fresh bounded remaining-region source profiles."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy


def main(stage,part):
    base='carrand_fit_region_143_source_plan_v1' if stage in ('plan','verify') else 'carrand_fit_region_121_context_part_01_v1'
    cfg=read(P+base+'.json');cfg.pop('initial_region',None)
    cfg['inputs']['terrain']=ref(P+'carrand_saral_terrain_v17.json')
    terrain=read(P+'carrand_saral_terrain_v17.json')
    for key in ('native_bank_control','native_valley_control'):
        cfg['inputs'][key]=terrain['inputs'][key]
        # Older author-control references are SHA-only; bind the actual size.
        if stage!='part':cfg['inputs'][key]=ref(cfg['inputs'][key]['path'])
    # Preserve the original comparison references expected by the physical reader.
    cfg['execution']['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    r,rr=passed('carrand_pocket_bed_verified_v1');cfg['inputs']['pocket_verification']=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='pocket_repair_current',receipt=rr,control=r['result']['control']))
    if stage=='plan':
        module='plan_carrand_remaining_sources_v1';name='carrand_remaining_source_plans_v1';cfg['already_prepared_regions']=[4,12,121,143]
    else:
        r,rr=passed('carrand_remaining_source_plans_v1');cfg['inputs']['plan']=r['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='remaining_source_plan',receipt=rr,control=r['result']['control']))
        if stage=='verify':module='verify_carrand_remaining_sources_v1';name='carrand_remaining_source_plans_verified_v1'
        else:
            r,rr=passed('carrand_remaining_source_plans_verified_v1');cfg['inputs']['plan_verification']=r['result']['control']
            cfg['execution']['prerequisites'].append(dict(stage='remaining_plan_verified',receipt=rr,control=r['result']['control']))
            cfg['part']=part;module='export_carrand_preparation_context_v4';name='carrand_remaining_source_part_%02d_v1'%part
    cfg['worker_module']=module;cfg['worker_source']=ref(T+module+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','prepare_carrand_remaining_sources_v1.py','carrand_native_land_priority_v2.py','carrand_native_land_priority_v1.py','carrand_saral_terrain_reader_v14.py'):
        sources[T+n]=ref(T+n)
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json');validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['plan','verify','part']);p.add_argument('--part',type=int);args=p.parse_args();main(args.stage,args.part)
