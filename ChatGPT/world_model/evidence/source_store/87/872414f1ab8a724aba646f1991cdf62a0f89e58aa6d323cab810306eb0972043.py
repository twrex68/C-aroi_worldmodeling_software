"""Stdlib-only profiles for the complete Region 121 pass preparation."""
import argparse
import copy
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import bound,validate_policy


def prepare(stage,noise_id=None):
    source,sr=passed('carrand_region121_source_extended_v1')
    plan,pr=passed('carrand_fit_region_121_source_plan_v2')
    assert read(source['result']['control']['path'])['initial_region']==121
    cfg=copy.deepcopy(read(P+'carrand_fit_region_143_saddle_geometry_v1.json'))
    deps=read(cfg['inputs']['provenance_dependencies']['path'])
    execution=copy.deepcopy(read(P+'carrand_postgrowth_groups_v1.json')['execution'])
    execution['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
    execution['prerequisites'] += [dict(stage='regional_source',receipt=sr,control=source['result']['control']),
                                  dict(stage='regional_source_plan',receipt=pr,control=plan['result']['control'])]
    cfg['inputs'].update(regional_source=source['result']['control'],plan=read(source['result']['control']['path'])['extended_plan'],
        terrain=ref(P+'carrand_saral_terrain_v17.json'),noise_source=ref('v3_new_world/modeling/scripts/cearoi_noise_v1.py'))
    cfg['initial_region']=121
    specs={f'start{s}':dict(id=f'start{s}',scale_km=s,keys=['lp','lem_v19','pass_start',s],octaves=2,driver_dtype='<f4') for s in (12,6,3)}
    specs['rim6']=dict(id='rim6',scale_km=6,keys=['lp','lem_v20','pass_rim',6],octaves=2,driver_dtype='<f8')
    modules=dict(geometry='build_carrand_held_region_geometry_v1',noise='build_carrand_held_noise_v2',
                 donors='build_carrand_held_donors_v1',application='build_carrand_held_saddles_v2',
                 verification='verify_carrand_held_saddles_v2',support='inspect_carrand_fit_region_preparation_v2')
    suffixes=dict(geometry='saddle_geometry',noise='saddle_noise_'+str(noise_id),donors='saddle_donors',
                  application='saddles_applied',verification='saddles_verified',support='preparation_support')
    module=modules[stage];name='carrand_fit_region_121_'+suffixes[stage]+('_v3' if stage in ('application','verification','support') else '_v2')
    def dependency(key,stem):
        r,rr=passed(stem);cfg['inputs'][key]=r['result']['control']
        execution['prerequisites'].append(dict(stage=key,receipt=rr,control=r['result']['control']))
    if stage!='geometry':dependency('held_geometry','carrand_fit_region_121_saddle_geometry_v2')
    if stage=='noise':cfg['noise']=specs[noise_id]
    if stage in ('application','verification','support'):
        dependency('saddle_donors','carrand_fit_region_121_saddle_donors_v2')
        cfg['noises']={}
        for key in specs:
            r,rr=passed('carrand_fit_region_121_saddle_noise_'+key+'_v2')
            cfg['noises'][key]=r['result']['control']
            execution['prerequisites'].append(dict(stage='noise_'+key,receipt=rr,control=r['result']['control']))
    if stage in ('verification','support'):dependency('saddle_application','carrand_fit_region_121_saddles_applied_v3')
    if stage=='support':dependency('saddle_verified','carrand_fit_region_121_saddles_verified_v3')
    sources={r['path']:r for r in deps['sources']}
    for n in (module+'.py','carrand_held_saddles_v1.py','launch_carrand_scoped_worker_v5.py','prepare_carrand_region121_saddles_v3.py'):
        sources[T+n]=ref(T+n)
    sources['v3_new_world/modeling/scripts/cearoi_noise_v1.py']=cfg['inputs']['noise_source']
    deps['sources']=[sources[k] for k in sorted(sources)]
    for r in deps['sources']:bound(r)
    save(P+name+'_dependencies.json',deps)
    cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    cfg.update(execution=execution,worker_module=module,worker_source=ref(T+module+'.py'))
    validate_policy(cfg);save(P+name+'.json',cfg)
    return E+name+'.json'


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('stage',choices=['geometry','noise','donors','application','verification','support'])
    parser.add_argument('--noise-id',choices=['start12','start6','start3','rim6']);args=parser.parse_args()
    print(prepare(args.stage,args.noise_id))
