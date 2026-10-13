"""Build bounded whole-schedule jobs from the63 verified working grids."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy
from carrand_durable_metadata_v1 import save


def prepare(region,chunk):
    result,receipt=passed('carrand_remaining_fine_verify_v1');batch=read(result['result']['control']['path'])
    selected=[r for r in batch['regions'] if r['initial_region']==region];assert len(selected)==1
    row=selected[0];child=read(row['profile']['path'])
    cfg=read(P+'carrand_fit_region_121_growth_step_v1.json')
    for key in ('driver','regional_source','preparation','fine_start','return_rounding','dry_outlet_proof'):
        cfg['inputs'][key]=child['inputs'][key]
    cfg['inputs']['source']=cfg['inputs']['regional_source'];cfg['inputs']['source_verified']=cfg['inputs']['regional_source']
    cfg['inputs']['fine_grid']=row['control'];cfg['inputs']['native_geometry']=row['geometry']
    cfg['inputs']['original_worker']=ref(T+'grow_carrand_fit_region_step_v3.py')
    cfg['inputs']['resampling_batch']=result['result']['control'];cfg['chunk_steps']=chunk
    cfg['execution']=child['execution'];cfg['execution']['phase']='growth'
    cfg['execution']['prerequisites']=[]
    for stage,stem in (('native_source','carrand_remaining_numeric_sources_verified_v1'),
                       ('driver_preparation','carrand_remaining_preparation_verified_v2'),
                       ('resampling','carrand_remaining_fine_verify_v1'),
                       ('checkpoint','carrand_floor_recovery_verified_v1')):
        gate,gate_receipt=passed(stem)
        cfg['execution']['prerequisites'].append(dict(stage=stage,receipt=gate_receipt,control=gate['result']['control']))
    cfg['worker_module']='grow_carrand_small_region_full_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
    sources={r['path']:r for r in read(cfg['inputs']['provenance_dependencies']['path'])['sources']}
    for r in read(child['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r,r['path']
        sources[r['path']]=r
    for name in ('grow_carrand_small_region_full_v1.py','prepare_carrand_small_growth_v1.py','prepare_carrand_small_growth_v2.py','prepare_carrand_small_growth_v3.py','carrand_durable_metadata_v1.py'):
        sources[T+name]=ref(T+name)
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources']=[sources[k] for k in sorted(sources)]
    cfg['algorithm_signature']='carrand-small-region-%03d-full-v1|'%region+'|'.join(r['sha256'] for r in (
        cfg['inputs']['fine_grid'],cfg['inputs']['engine'],cfg['inputs']['driver'],cfg['worker_source'],
        ref(T+'saral_driver_growth_state_v4.py'),ref(T+'carrand_erosion_floor_v2.py'),
        ref('v3_new_world/modeling/scripts/cearoi_erosion_v7.py')))
    name='carrand_small_region_%03d_full_c%03d_v3'%(region,chunk)
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('region',type=int);p.add_argument('--chunk',type=int,choices=(50,300),default=50);a=p.parse_args()
    prepare(a.region,a.chunk)
