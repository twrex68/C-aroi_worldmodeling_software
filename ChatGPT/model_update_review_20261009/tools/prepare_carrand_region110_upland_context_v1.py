"""Bind a search over already verified real upland context cells."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='region110_context_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','locate'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Locate and prove real context support for region110 original active transient branch; finish active erosion before serial bounded work. No artificial upland or ownership change.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_spatial_measurements_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
for key,stem in (('candidate','carrand_growth_expanded_saddles_v2'),('candidate_verified','carrand_growth_expanded_saddles_verified_v2'),('spatial','carrand_growth_spatial_measurements_v2')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='region110_'+key,receipt=rr,control=r['result']['control']))
cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid']
sources={r['path']:r for r in deps['sources']}
for name in ('locate_carrand_region110_upland_context_v1','prepare_carrand_region110_upland_context_v1'):sources[T+name+'.py']=ref(T+name+'.py')
stem='carrand_region110_upland_context_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='locate_carrand_region110_upland_context_v1',worker_source=ref(T+'locate_carrand_region110_upland_context_v1.py'))
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
