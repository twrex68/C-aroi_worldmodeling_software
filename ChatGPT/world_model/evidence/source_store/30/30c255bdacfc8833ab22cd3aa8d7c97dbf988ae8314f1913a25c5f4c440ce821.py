"""Bound exact600-step regional jobs; pilot first, then verified-equivalent queue."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_scoped_worker_v5 import validate_policy

def prepare(region,chunk=50,pilot=False):
    held('texture_working_growth_v1')
    result,receipt=passed('carrand_texture_fine_verify_v1');batch=read(result['result']['control']['path'])
    selected=[r for r in batch['regions'] if r['initial_region']==region];assert len(selected)==1
    largest=max(batch['regions'],key=lambda r:r['model_cells'])
    if pilot:assert region==largest['initial_region']==77 and chunk in (50,600)
    else:assert chunk==50
    row=selected[0];child=read(row['profile']['path'])
    assert row['inherited_tile_steps']==600
    cfg=read(P+'carrand_fit_region_121_growth_step_v1.json')
    for key in ('driver','regional_source','preparation','fine_start','return_rounding','dry_outlet_proof'):
        cfg['inputs'][key]=child['inputs'][key]
    cfg['inputs']['source']=cfg['inputs']['regional_source'];cfg['inputs']['source_verified']=cfg['inputs']['regional_source']
    cfg['inputs']['fine_grid']=row['control'];cfg['inputs']['native_geometry']=row['geometry']
    cfg['inputs']['original_worker']=ref(T+'grow_carrand_fit_region_step_v3.py')
    cfg['inputs']['resampling_batch']=result['result']['control'];cfg['chunk_steps']=chunk
    cfg['execution']=child['execution'];cfg['execution']['phase']='growth';cfg['execution']['prerequisites']=[]
    for stage,stem in (('native_source','carrand_texture_numeric_sources_verified_v1'),
        ('driver_preparation','carrand_texture_preparation_verified_v2'),('resampling','carrand_texture_fine_verify_v1'),
        ('checkpoint','carrand_floor_recovery_verified_v1')):
        gate,gate_receipt=passed(stem);cfg['execution']['prerequisites'].append(dict(stage=stage,receipt=gate_receipt,control=gate['result']['control']))
    if not pilot:
        gate,rr=passed('carrand_texture_growth_equivalence_v1');proof=read(gate['result']['control']['path'])
        assert proof['exact_whole_schedule_equivalence'] and proof['completed_steps']==600
        cfg['inputs']['full_schedule_equivalence']=gate['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='full600_equivalence',receipt=rr,control=gate['result']['control']))
    cfg['worker_module']='grow_carrand_small_region_full_v2';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
    sources={r['path']:r for r in read(cfg['inputs']['provenance_dependencies']['path'])['sources']}
    for r in read(child['inputs']['provenance_dependencies']['path'])['sources']:
        if r['path'] in sources:assert sources[r['path']]==r,r['path']
        sources[r['path']]=r
    for name in ('grow_carrand_small_region_full_v1','grow_carrand_small_region_full_v2',
        'prepare_carrand_full_growth_sources_v1','prepare_carrand_full_growth_sources_v2','repair_carrand_full_growth_builder_v1',
        'prepare_carrand_texture_growth_v1','carrand_controller_identity_v2','carrand_process_identity_v2','carrand_durable_metadata_v1'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps=read(cfg['inputs']['provenance_dependencies']['path']);deps['sources']=[sources[k] for k in sorted(sources)]
    cfg['algorithm_signature']='carrand-texture-region-%03d-full-v1|'%region+'|'.join(r['sha256'] for r in (
        cfg['inputs']['fine_grid'],cfg['inputs']['engine'],cfg['inputs']['driver'],cfg['worker_source'],
        ref(T+'saral_driver_growth_state_v4.py'),ref(T+'carrand_erosion_floor_v2.py'),ref('v3_new_world/modeling/scripts/cearoi_erosion_v7.py')))
    name='carrand_texture_region_%03d_full_c%03d_v1'%(region,chunk)
    for p in (P+name+'.json',P+name+'_dependencies.json',E+name+'.json',E+name+'.work'):assert not (ROOT/p).exists(),p
    save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
    validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json',flush=True);return name

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('region',type=int);ap.add_argument('--chunk',type=int,choices=(50,600),default=50);ap.add_argument('--pilot',action='store_true')
    a=ap.parse_args();prepare(a.region,a.chunk,a.pilot)
