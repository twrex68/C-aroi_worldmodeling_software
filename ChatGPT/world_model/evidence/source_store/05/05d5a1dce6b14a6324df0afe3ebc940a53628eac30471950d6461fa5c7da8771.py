"""Close preparation operands at a fresh cooperative numerical boundary."""
import argparse,datetime
from prepare_carrand_region143_context_v3 import P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_preparation_v1'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('hold','prepare'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Bind verified operands and execute original native preparation for52 computation contexts; retain all source masks and output arrays. Serial bounded jobs after active erosion.'));print(s);raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_global_stamp_mask_verified_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path']);base=read(P+'carrand_remaining_preparation_part_1_v2.json')
for key,stem in (('spatial_contexts','carrand_growth_spatial_measurements_v3'),('geometry_verified','carrand_growth_geometry_verified_v1'),('stamp_verified','carrand_global_stamp_mask_verified_v1'),('noise_verified','carrand_growth_noise_verified_v1'),('saddle_verified','carrand_growth_expanded_saddles_verified_v3')):
    r,rr=passed(stem);cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='closed_growth_'+key,receipt=rr,control=r['result']['control']))
for key in ('inherited_args','region_bindings','global_groups'):cfg['inputs'][key]=base['inputs'][key]
cfg['inputs'].update(boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid']
module='close_carrand_growth_inputs_v1';stem='carrand_growth_preparation_inputs_v1';sources={r['path']:r for r in deps['sources']}
for r in read(base['inputs']['provenance_dependencies']['path'])['sources']:
    if r['path'] in sources:assert sources[r['path']]==r
    sources[r['path']]=r
for name in (module,'prepare_carrand_growth_inputs_v1'):sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'));validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
