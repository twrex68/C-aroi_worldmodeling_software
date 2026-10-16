"""Freeze an exact continuation after loss of a cooperatively held controller."""
import copy
import datetime
import os
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import require_quiescent
from launch_carrand_scoped_worker_v5 import bound,validate_policy

observation=require_quiescent()
chain=E+'carrand_continuation_chain_v2/'
ack=read(chain+'ACK_texture_dependencies_v1.json')
assert not ack['worker_active'] and not ack['numerical_job_interrupted']
assert ack['next_task']['region']==121 and ack['next_task']['step']==145
starts=sorted((ROOT/chain).glob('JOB_*_START.json'))
results=sorted((ROOT/chain).glob('JOB_*_RESULT.json'))
assert len(starts)==len(results)==109
for start,result in zip(starts,results):
    s=read(start.relative_to(ROOT).as_posix());r=read(result.relative_to(ROOT).as_posix())
    assert s['task']==r['task'] and r['passed']
    bound(r['receipt']);bound(r['control'])
assert read(chain+'JOB_0109_RESULT.json')['completed_steps']==144
assert not any((ROOT/chain/name).exists() for name in ('COMPLETE.json','STOPPED.json','RELEASE_texture_dependencies_v1.json'))
incident=E+'carrand_controller_interruption_v3.json'
save(incident,dict(schema='carrand-controller-interruption-v3',observation=observation,
    prior_controller_pid=21780,prior_creation_filetime=134363945879720415,controller_absent=True,
    no_live_numerical_python_worker=True,previous_turn_made_progress=True,
    last_result=ref(chain+'JOB_0109_RESULT.json'),boundary_ack=ref(chain+'ACK_texture_dependencies_v1.json'),
    boundary_hold=ref(chain+'HOLD_texture_dependencies_v1.json'),start=ref(chain+'START.json'),
    starts_and_results=109,unfinished_numerical_job=False,
    cause='Controller is absent. Its last recorded state was an acknowledged idle boundary; cause and exit time are unknown. No reboot is inferred.',
    recovery='Revalidate saved arrays and journals, retain the historical hold, create a fresh controller at Region121 step145. No completed computation is rerun.'))

old_controller=(ROOT/T/'run_carrand_continuation_chain_v2.py').read_bytes()
new_controller=old_controller.replace(b'carrand_continuation_chain_v2',b'carrand_continuation_chain_v3').replace(b'carrand_continuation_plan_v2',b'carrand_continuation_plan_v3').replace(b'carrand_reboot_recovery_v1',b'carrand_boundary_recovery_v1')
with (ROOT/T/'run_carrand_continuation_chain_v3.py').open('xb') as f:
    f.write(new_controller);f.flush();os.fsync(f.fileno())

old=read(P+'carrand_continuation_plan_v2.json');plan=copy.deepcopy(old)
plan.update(schema='carrand-continuation-plan-v3',supersedes=ref(P+'carrand_continuation_plan_v2.json'),
    interruption=ref(incident),remaining_small_regions=[],retained_states=[],remaining_jobs=1566,
    scope='All63 original small regions complete. Resume four unchanged larger schedules from exact published checkpoints; previous controller was idle at loss. Additional59 texture regions are a separate unfinished queue.')
plan['large_blocks'][0].update(parent_stem='carrand_fit_region_121_segment_144_v1',first_step=145)
sources={r['path']:r for r in old['sources']}
for block in plan['large_blocks']:
    stem=block['parent_stem'];receipt,rr=passed(stem);control=read(receipt['result']['control']['path'])
    done=block['first_step']-1
    assert control['completed_steps']==done and control['inherited_total_steps']==block['total']
    plan['retained_states'].append(dict(region=block['region'],done=done,total=block['total'],receipt=rr,control=receipt['result']['control']))
    cfg=read(P+stem+'.json')
    for r in [ref(P+stem+'.json'),*cfg['inputs'].values(),*read(cfg['inputs']['provenance_dependencies']['path'])['sources']]:
        if r['path'] in sources:assert sources[r['path']]==r
        sources[r['path']]=r
    next_stem=block['stem_pattern']%block['first_step']
    for path in (P+next_stem+'.json',P+next_stem+'_dependencies.json',E+next_stem+'.json',E+next_stem+'.work'):
        assert not (ROOT/path).exists(),path
for name in ('prepare_carrand_boundary_recovery_v1.py','verify_carrand_boundary_recovery_v1.py',
             'carrand_process_identity_v2.py','run_carrand_continuation_chain_v3.py'):
    sources[T+name]=ref(T+name)
for r in sources.values():bound(r)
plan['sources']=[sources[k] for k in sorted(sources)]
proof,proof_ref=passed('carrand_incremental_native_returns_v3_verified')
plan['completed_original_small_regions']=dict(count=63,receipt=proof_ref,control=proof['result']['control'])
assert sum(b['total']-b['first_step']+1 for b in plan['large_blocks'])==1566
save(P+'carrand_continuation_plan_v3.json',plan)
cfg=read(P+'carrand_reboot_recovery_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
deps['sources']=plan['sources'];save(P+'carrand_boundary_recovery_v1_dependencies.json',deps)
catalogue,_=passed('carrand_bounded_preservation_v6')
cfg['inputs']=dict(runtime_probe=cfg['inputs']['runtime_probe'],
    provenance_dependencies=ref(P+'carrand_boundary_recovery_v1_dependencies.json'),
    plan=ref(P+'carrand_continuation_plan_v3.json'),preservation=catalogue['result']['control'],
    interruption=ref(incident),old_forensics=ref(E+'carrand_controller_interruption_v2.json'),
    completed_small=proof['result']['control'])
cfg['worker_module']='verify_carrand_boundary_recovery_v1';cfg['worker_source']=ref(T+'verify_carrand_boundary_recovery_v1.py')
validate_policy(cfg);save(P+'carrand_boundary_recovery_v1.json',cfg)
print(dict(profile=P+'carrand_boundary_recovery_v1.json',remaining_jobs=1566,source_pins=len(sources),prior_controller_absent=True))
