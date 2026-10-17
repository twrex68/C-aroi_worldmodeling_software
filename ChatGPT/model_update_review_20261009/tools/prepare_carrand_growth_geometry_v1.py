"""Bind independent geometry and whole-group proof at a cooperative boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_geometry_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','prepare'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Independently verify preparation geometry and complete native island-group maxima; serial bounded work after active erosion.'))
    print(s);raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_driver_requirements_v4.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
for key,stem in (('spatial_contexts','carrand_growth_spatial_measurements_v3'),('noise_verified','carrand_growth_noise_verified_v1')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='independent_geometry_'+key,receipt=rr,control=r['result']['control']))
cfg['inputs']['global_groups_verified']=ref(E+'carrand_global_pass_donors_verified_v1.work/CARRAND_GLOBAL_PASS_DONORS_VERIFIED_v1.json')
cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid']
module='verify_carrand_growth_geometry_v1';stem='carrand_growth_geometry_verified_v1'
sources={r['path']:r for r in deps['sources']}
for name in (module,'prepare_carrand_growth_geometry_v1'):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
