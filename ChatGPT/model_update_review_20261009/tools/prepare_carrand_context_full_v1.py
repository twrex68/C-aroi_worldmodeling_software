"""Bind remaining verified rows-up contexts to inherited full erosion schedules."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
region=int(sys.argv[1]);assert region not in (165,213,195)
held('context_schedules_v1')
verified,vr=passed('carrand_local_inputs_verified_v1');batch=read(verified['result']['control']['path'])
rows=[r for r in batch['regions'] if r['initial_region'] not in (165,213)]
assert len(rows)==49 and len({r['initial_region'] for r in rows})==49
row=next(r for r in rows if r['initial_region']==region);grid=read(row['control']['path'])
assert grid['passed'] and grid['full_resampling_verified'] and grid['model_cells']<=900000
cfg=read(P+'carrand_local_region_165_full_v1.json')
cfg['initial_region']=region;cfg['chunk_steps']=50
cfg['inputs'].pop('segmented_completed')
cfg['inputs'].update(fine_grid=row['control'],fine_start=grid['inputs']['fine_start'],native_geometry=grid['inputs']['geometry'],
    boundary_hold=ref(CHAIN+'HOLD_context_schedules_v1.json'),boundary_ack=ref(CHAIN+'ACK_context_schedules_v1.json'))
cfg['execution']['prerequisites']=[r for r in cfg['execution']['prerequisites'] if r['stage']!='growth']
for pilot in (165,213):
    r,rr=passed('carrand_local_region_%03d_equivalence_v1'%pilot)
    c=read(r['result']['control']['path']);assert c['exact_whole_schedule_equivalence']
    cfg['inputs']['full_replay_%03d'%pilot]=r['result']['control']
    cfg['execution']['prerequisites'].append(dict(stage='full_replay_%03d'%pilot,receipt=rr,control=r['result']['control']))
refs=[row['control'],cfg['inputs']['engine'],cfg['inputs']['driver']]+[ref(T+n+'.py') for n in ('grow_carrand_fit_region_step_v4','carrand_local_native_return_v1','saral_driver_growth_state_v4','carrand_erosion_floor_v2')]
cfg['algorithm_signature']='carrand-local-return-growth-v1|'+'|'.join(r['sha256'] for r in refs)
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
sources[T+'prepare_carrand_context_full_v1.py']=ref(T+'prepare_carrand_context_full_v1.py')
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_context_region_%03d_full_v1'%region
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg)
print(dict(report=E+stem+'.json',region=region,model_cells=grid['model_cells'],steps=grid['inherited_tile_steps']))
