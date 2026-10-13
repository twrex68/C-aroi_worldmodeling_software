"""Freeze the unfinished queue and the exact preceding source/checkpoint closure."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,save,passed
from launch_carrand_scoped_worker_v5 import bound,validate_policy

incident=read(E+'carrand_controller_interruption_v1.json')
assert incident['live_carrand_python_processes']==0 and not incident['numerical_worker_failure_observed']
pins={}
def add(r):
    bound(r)
    if r['path'] in pins:assert pins[r['path']]==r,('source_identity_conflict',r['path'])
    pins[r['path']]=r
for c in incident['controllers']:
    s=read(bound(c['start']).relative_to(ROOT).as_posix())
    for r in s['sources']:add(r)
small=read(E+'carrand_small_growth_chain_v1/START.json')
remaining=[i for i in small['regions'] if i not in (5,16)]
assert len(remaining)==59 and remaining[0]==38
states=[]
items=[(i,300,300,'carrand_small_region_%03d_full_c050_v2'%i) for i in (66,7,5,16)]
items += [(121,93,600,'carrand_fit_region_121_segment_093_v1'),(143,57,600,'carrand_fit_region_143_segment_057_v2'),
          ('northern',31,300,'carrand_northern_segment_031_v2'),(12,2,300,'carrand_fit_region_012_segment_002_v1')]
for region,done,total,stem in items:
    r,rr=passed(stem);c=read(r['result']['control']['path'])
    assert c['completed_steps']==done and c['inherited_total_steps']==total
    states.append(dict(region=region,done=done,total=total,receipt=rr,control=r['result']['control']))
    cfg=read(P+stem+'.json')
    for s in read(cfg['inputs']['provenance_dependencies']['path'])['sources']:add(s)
    for s in cfg['inputs'].values():add(s)
    add(ref(P+stem+'.json'))
blocks=[dict(region=121,parent_stem=items[4][3],first_step=94,total=600,builder='prepare_carrand_region121_growth_v1.py',stem_pattern='carrand_fit_region_121_segment_%03d_v1'),
    dict(region=143,parent_stem=items[5][3],first_step=58,total=600,builder='prepare_carrand_region143_growth_v2.py',stem_pattern='carrand_fit_region_143_segment_%03d_v2'),
    dict(region='northern',parent_stem=items[6][3],first_step=32,total=300,builder='prepare_carrand_northern_segment_v2.py',stem_pattern='carrand_northern_segment_%03d_v2'),
    dict(region=12,parent_stem=items[7][3],first_step=3,total=300,builder='prepare_carrand_region012_segment_v2.py',stem_pattern='carrand_fit_region_012_segment_%03d_v2')]
for b in blocks:
    add(ref(T+b['builder']))
    stem=b['stem_pattern']%b['first_step']
    for p in (P+stem+'.json',P+stem+'_dependencies.json',E+stem+'.json',E+stem+'.work'):assert not (ROOT/p).exists(),p
for i in remaining:
    stem='carrand_small_region_%03d_full_c050_v2'%i
    for p in (P+stem+'.json',P+stem+'_dependencies.json',E+stem+'.json',E+stem+'.work'):assert not (ROOT/p).exists(),p
for name in ('prepare_carrand_continuation_v1.py','verify_carrand_continuation_preflight_v1.py','run_carrand_continuation_chain_v1.py','launch_carrand_continuation_chain_v1.ps1'):
    add(ref(T+name))
plan=dict(schema='carrand-continuation-plan-v1',interruption=ref(E+'carrand_controller_interruption_v1.json'),
    remaining_small_regions=remaining,large_blocks=blocks,retained_states=states,sources=[pins[k] for k in sorted(pins)],
    remaining_jobs=len(remaining)+sum(b['total']-b['first_step']+1 for b in blocks),serial=True,automatic_retry=False,
    old_controller_holds_retained=True,policy=ref(P+'carrand_northern_execution_policy_v4.json'),
    scope='Complete remaining raw-growth queue, followed by native assembly/fits and later terrain stages. Replacement orchestration only; no completed growth rerun or numerical recipe change.')
assert plan['remaining_jobs']==1676
save(P+'carrand_continuation_plan_v1.json',plan)
cfg=read(P+'carrand_native_return_delivery_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
deps['sources']=plan['sources'];stem='carrand_continuation_preflight_v1';save(P+stem+'_dependencies.json',deps)
cfg['inputs']=dict(runtime_probe=cfg['inputs']['runtime_probe'],provenance_dependencies=ref(P+stem+'_dependencies.json'),
    plan=ref(P+'carrand_continuation_plan_v1.json'),preservation=ref(E+'carrand_data_preservation_v52.json'),interruption=plan['interruption'])
cfg['worker_module']='verify_carrand_continuation_preflight_v1';cfg['worker_source']=ref(T+cfg['worker_module']+'.py')
cfg['execution']['phase']='policy-check';cfg['execution']['prerequisites']=[]
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
