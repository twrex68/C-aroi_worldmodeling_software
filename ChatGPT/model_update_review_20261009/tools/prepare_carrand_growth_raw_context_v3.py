"""Assemble measured whole-feature strips onto retained, verified raw contexts."""
import argparse
import copy
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='region110_context_v1';PLAN=E+'carrand_growth_raw_context_plan_v3.json'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','hold','assemble','verify'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Assemble six measured whole-feature extensions and independently verify source/saddle state; finish current erosion before serial bounded work.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
export,er=passed('carrand_region110_context_export_v1');proof,pr=passed('carrand_growth_raw_contexts_verified_v2');raw,rr=passed('carrand_growth_raw_contexts_v2')
extensions=read(E+'carrand_region110_context_export_plan_v1.json');bridge=read(E+'carrand_growth_expanded_source_bridge_v2.json')
if a.phase=='plan':
    prior=read(E+'carrand_growth_raw_context_plan_v2.json');plan=copy.deepcopy(prior)
    oldrows={r['initial_region']:r for r in read(raw['result']['control']['path'])['regions']};by_source={r['initial_region']:r for r in bridge['regions']};changes={r['initial_region']:r for r in extensions['regions']}
    for row in plan['regions']:
        label=row['initial_region'];old=oldrows[label];src=by_source[label];doc=read(src['control']['path']);b=old['context_bbox'];assert doc['native_bbox']==b and doc['payload']==old['payload']
        ext=changes.get(label);c=ext['new_bbox'] if ext else b
        if ext:assert ext['old_bbox']==b
        row.update(source=src['control'],source_bbox=b,context_bbox=c,source_cells=(b[1]-b[0])*(b[3]-b[2]),context_cells=(c[1]-c[0])*(c[3]-c[2]),export_tiles=ext['tiles'] if ext else [],reusable_provider=None)
    plan['parts']=extensions['parts'];plan['context_cells']=sum(r['context_cells'] for r in plan['regions']);assert plan['context_cells']==11266027
    plan['inputs'].update(prior_raw=raw['result']['control'],prior_raw_verified=proof['result']['control'],extension_export=export['result']['control'],source_bridge=ref(E+'carrand_growth_expanded_source_bridge_v2.json'))
    plan['resource_estimates']=[dict(initial_region=r['initial_region'],context_cells=r['context_cells'],estimated_peak_bytes=r['context_cells']*(6*sum(plan['field_widths'].values())+80)+2*1024**3) for r in plan['regions']]
    assert max(r['estimated_peak_bytes'] for r in plan['resource_estimates'])<12_000_000_000
    plan['scope']='All52 raw contexts retained with one real neighboring-upland context extension. Initial source masks unchanged; no new fitting target or erosion admitted. Saddle state and spatial closure must be reproven on enlarged frames.'
    save(PLAN,plan);print(dict(plan=PLAN,context_cells=plan['context_cells'],estimated_peak_bytes=max(r['estimated_peak_bytes'] for r in plan['resource_estimates'])));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_raw_contexts_verified_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(plan=ref(PLAN),context_schedule=ref(E+'carrand_region110_context_export_plan_v1.json'),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'))
cfg['controller_pid']=state['controller_pid'];cfg['parts']=[dict(receipt=er,control=export['result']['control'])]
for key,r,receipt in (('prior_full_raw',proof,pr),('measured_extensions',export,er)):
    cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='region110_context_'+key,receipt=receipt,control=r['result']['control']))
stem='carrand_growth_raw_contexts_v3';module='assemble_carrand_growth_raw_context_v1'
if a.phase=='verify':
    r,receipt=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='region110_raw_assembled',receipt=receipt,control=r['result']['control']))
    stem='carrand_growth_raw_contexts_verified_v3';module='verify_carrand_growth_raw_context_v1'
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_growth_raw_context_v3.py']=ref(T+'prepare_carrand_growth_raw_context_v3.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-exact-whole-feature-extension-v2|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))
