"""Prepare one native25-step continuation only after exact native recovery proof."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held
from launch_carrand_native_worker_v1 import validate_policy
parentstem=sys.argv[1];goal=int(sys.argv[2]);assert parentstem.replace('_','').isalnum()
held('native195_growth_v1');cfg=read(P+'carrand_native195_prefix025_v2.json')
r,rr=passed(parentstem);parent=read(r['result']['control']['path'])
assert parent['initial_region']==195 and parent['full_growth_step_verified'] and parent['chunk_steps']==25
assert parent['algorithm_signature']==cfg['algorithm_signature'] and goal==parent['completed_steps']+25<=600
cfg['inputs']['previous_growth']=r['result']['control'];cfg['inputs']['original_worker']=ref(T+'grow_carrand_native195_v1.py')
cfg['execution']['prerequisites'].append(dict(stage='growth',receipt=rr,control=r['result']['control']))
r,rr=passed('carrand_native195_recovery_v2');cfg['inputs']['segment_proof']=r['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='native_recovery',receipt=rr,control=r['result']['control']))
r,rr=passed('carrand_native195_prefix_verified_v1');proof=read(r['result']['control']['path'])
assert proof['exact_native_prefix_equivalence'] and proof['compared_steps']==50 and proof['maximum_float64_difference_m']==0
cfg['inputs']['native_continuation_proof']=r['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='native_continuation',receipt=rr,control=r['result']['control']))
cfg.update(target_step=goal,worker_module='grow_carrand_native195_segment_v1',worker_source=ref(T+'grow_carrand_native195_segment_v1.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for n in ('grow_carrand_native195_segment_v1','prepare_carrand_native195_segment_v2','stage_carrand_native195_continuation_v1','stage_carrand_native195_segment_v1','carrand_segmented_growth_v3'):
    sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];stem='carrand_native195_segment_%03d_v1'%goal
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
