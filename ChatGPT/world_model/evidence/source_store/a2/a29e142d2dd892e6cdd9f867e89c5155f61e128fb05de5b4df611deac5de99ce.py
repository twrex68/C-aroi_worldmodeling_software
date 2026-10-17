"""Bind an independent uninterrupted run after the entire segmented schedule passes."""
import sys
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
region=int(sys.argv[1]);assert region in (165,213)
held('local_schedules_v1')
total=600 if region==165 else 300
r,rr=passed('carrand_local_region_%03d_segment_%03d_v1'%(region,total))
c=read(r['result']['control']['path']);assert c['raw_growth_complete'] and c['completed_steps']==total
cfg=read(P+'carrand_local_region_%03d_growth_v2.json'%region)
cfg['inputs']['original_worker']=ref(T+'grow_carrand_fit_region_step_v4.py')
cfg['inputs']['segmented_completed']=r['result']['control']
cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_local_schedules_v1.json')
cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_local_schedules_v1.json')
cfg['execution']['prerequisites'].append(dict(stage='growth',receipt=rr,control=r['result']['control']))
cfg.update(chunk_steps=total,worker_module='grow_carrand_local_region_full_v1',worker_source=ref(T+'grow_carrand_local_region_full_v1.py'))
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={x['path']:x for x in deps['sources']}
for n in ('grow_carrand_local_region_full_v1','stage_carrand_local_full_v1','prepare_carrand_local_full_v1'):
    sources[T+n+'.py']=ref(T+n+'.py')
deps['sources']=[sources[k] for k in sorted(sources)]
stem='carrand_local_region_%03d_full_v1'%region
save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
