"""Unchanged Region12 segment recipe under the already approved policyv4."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import validate_policy

ap=argparse.ArgumentParser();ap.add_argument('--step',type=int,required=True);ap.add_argument('--parent',required=True);a=ap.parse_args()
r,rr=passed(a.parent);parent=read(r['result']['control']['path'])
assert parent['full_growth_step_verified'] and parent['initial_region']==12 and parent['completed_steps']==a.step-1 and 3<=a.step<=300
cfg=read(P+'carrand_fit_region_012_growth_step_v1.json')
assert cfg['algorithm_signature']==parent['algorithm_signature']
cfg['target_step']=a.step;cfg['inputs']['original_worker']=cfg['worker_source'];cfg['inputs']['previous_growth']=r['result']['control']
proof,pr=passed('carrand_segments_verified_v2');recovery,rc=passed('carrand_fit_region_012_recovery_verified_v1')
cfg['inputs']['segment_proof']=proof['result']['control'];cfg['worker_module']='grow_carrand_fit_region_segment_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
cfg['execution']['policy']=ref(P+'carrand_northern_execution_policy_v4.json')
cfg['execution']['prerequisites'] += [dict(stage='growth',receipt=rr,control=r['result']['control']),dict(stage='full_recovery',receipt=rc,control=recovery['result']['control']),dict(stage='segmentation',receipt=pr,control=proof['result']['control'])]
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
for name in ('grow_carrand_fit_region_segment_v1.py','carrand_segmented_growth_v2.py','prepare_carrand_region012_segment_v2.py','launch_carrand_scoped_worker_v5.py'):
    sources[T+name]=ref(T+name)
deps['sources']=[sources[k] for k in sorted(sources)]
name='carrand_fit_region_012_segment_%03d_v2'%a.step
save(P+name+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+name+'_dependencies.json')
validate_policy(cfg);save(P+name+'.json',cfg);print(E+name+'.json')
