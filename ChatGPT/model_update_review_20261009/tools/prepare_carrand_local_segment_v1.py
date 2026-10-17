"""Continue a proven localized journal without changing its chunk/signature."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
region=int(sys.argv[1]);parentstem=sys.argv[2];goal=int(sys.argv[3]);assert region in (165,213)
held('local_schedules_v1');cfg=read(P+'carrand_local_region_%03d_growth_v2.json'%region);r,rr=passed(parentstem);parent=read(r['result']['control']['path']);assert parent['passed'] and parent['full_growth_step_verified'] and parent['initial_region']==region
assert 1<=goal-parent['completed_steps']<=25 and goal<=parent['inherited_total_steps'];assert parent['algorithm_signature']==cfg['algorithm_signature']
cfg['inputs']['previous_growth']=r['result']['control'];cfg['inputs']['original_worker']=ref(T+'grow_carrand_fit_region_step_v4.py');cfg['execution']['prerequisites'].append(dict(stage='growth',receipt=rr,control=r['result']['control']))
r,rr=passed('carrand_local_region_%03d_recovery_v2'%region);cfg['inputs']['segment_proof']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='localized_recovery',receipt=rr,control=r['result']['control']))
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_local_schedules_v1.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_local_schedules_v1.json')
module='grow_carrand_fit_region_segment_v4';cfg.update(target_step=goal,worker_module=module,worker_source=ref(T+module+'.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for n in (module,'prepare_carrand_local_segment_v1','stage_carrand_local_segments_v1','carrand_segmented_growth_v2'):sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_local_region_%03d_segment_%03d_v1'%(region,goal);save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
