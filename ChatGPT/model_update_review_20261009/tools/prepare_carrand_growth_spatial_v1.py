"""Bind the original spatial-dependency survey under a new serial boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_spatial_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','measure'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Measure original spatial preparation dependencies for52 certified computational components; finish current erosion first. Preserve arrays and all unresolved gates.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_expanded_saddles_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
r,rr=passed('carrand_growth_expanded_saddles_verified_v1');cfg['inputs']['expanded_verified']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='expanded_source_saddles',receipt=rr,control=r['result']['control']))
cfg['inputs'].update(support_plan=ref(E+'carrand_growth_raw_context_plan_v1.json'),spatial_adaptation=ref(E+'carrand_growth_spatial_measure_adaptation_v1.json'),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'))
cfg['controller_pid']=state['controller_pid'];sources={r['path']:r for r in deps['sources']}
old=read(P+'carrand_texture_saddle_contexts_verified_v1.json')
for r in read(old['inputs']['provenance_dependencies']['path'])['sources']:
    if r['path'] in sources:assert sources[r['path']]['sha256']==r['sha256']
    sources[r['path']]=r
for name in ('stage_carrand_growth_spatial_measure_v1','carrand_growth_spatial_measure_v1','measure_carrand_growth_spatial_v1','prepare_carrand_growth_spatial_v1'):sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_growth_spatial_measurements_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='measure_carrand_growth_spatial_v1',worker_source=ref(T+'measure_carrand_growth_spatial_v1.py'),algorithm_signature='carrand-original-growth-spatial-measurement-v1|'+cfg['inputs']['candidate']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
