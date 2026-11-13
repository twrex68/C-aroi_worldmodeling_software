"""Reconcile metric initialization; reuse prior CAS/receipt/retention protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'mip12';O=B/'metric_initialization_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))

def write(p,raw):
    t=p.with_name(p.name+'.metric-init-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)

def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())

lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
seconds,capacity=806.82,5060366628
assert len(j['owners'])==862 and cl['owned_seconds_remaining']==seconds and cl['new_output_bytes_remaining']==capacity
assert j['candidate_attempts_used']==14 and cl['comparison_layouts_used_cumulative']==126
assert cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
paths=sorted(D.glob('*_owner.result.json'));assert len(paths)==8
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0
    expected=('WORKER_FAILURE',1) if p.name=='focused_r1_owner.result.json' else ('WORKER_EXITED',0)
    assert (d['state'],d['exit_code'])==expected
    st=read(Path(d['start_record']));assert d['elapsed_seconds']<=st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
assert sum(x['seconds'] for x in owners if 'focused_' in x['result'])<120
charged=sum(x['seconds'] for x in owners);assert charged<630;remaining=round(seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==386 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
for i in (1,2,3):assert sha(D/f'test_metric_initialization_r{i}.py')==read(D/f'focused_r{i}/out/TESTS.json')['test_sha256']
assert sha(R/'ChatGPT/world_model/tests/test_metric_initialization.py')==read(D/'focused_r4/out/TESTS.json')['test_sha256']
assert sha(D/'descriptor_before.py')==sha(R/'ChatGPT/world_model/district_descriptors.py')
diagnostic=D/'diagnose_r1/out/REPORT.json';verification=D/'verify_r1/out/VERIFICATION.json';d,v=read(diagnostic),read(verification)
assert d['initializer_precondition_pass'] and v['passed'] and v['diagnostic_sha256']==sha(diagnostic)
assert v['all_cells_checked']==11864181 and not v['terrain_generated']
for rel,h in d['code'].items():
    path=D/'adapter_before.py' if rel=='ChatGPT/world_model/district_carver.py' else R/rel
    assert sha(path)==h
for rel,h in v['code'].items():assert sha(R/rel)==h
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/METRIC_INITIALIZATION_PREFLIGHT_2026-11-12.md'
pointer=('**12 November - physical initialization and conditioning integrated.** Plains v139 and the explicit metric component profile connect physical noise coordinates, complete 1 km relief windows, spherical taper, initial channel widths, cut-only repair and four physical-grid descriptors. '
    'Scalar defaults and qualified Earth measurement identities remain unchanged. Independent real-control checks cover all 11,864,181 cells: fixed values exact, all numerical paths descend to witnessed ports and every proposed editable cell retains positive incision headroom (minimum 1.808677 m). '
    'This is not generated terrain. Full carver working-set/publication costs, real-unit control/receiving bindings and complete fine receiving banks remain open; the 262,144-cell component guard stays. '
    f'386 local tests pass, zero skips; eight owners closed, including the retained fixture failure. {remaining:.2f} owned seconds remain. Attempts 14/14 and layouts 126/126, zero available. '
    'Record: ChatGPT/world_model/METRIC_INITIALIZATION_PREFLIGHT_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();write(record,base)
body=('The real-frame carver still used square-pixel initialization and measurements after its routing became metric-aware. '
    'This extends the existing feasible constructor and adapter with physical noise-chart coordinates, complete clipped 1 km windows, spherical control taper, metre channel widths and physical-grid conditioning measurements. '
    'The explicit metric component uses the existing checkpoint/resume route. Legacy scalar outputs and qualified Earth measurement code remain unchanged.\n\n'
    'Independent checks cover all 11.86 million unchanged real controls: every fixed value is preserved, every numerical floor cell reaches a witnessed port, and the minimum incision reserve is 1.808677 m. '
    'The declared noise-chart distortion is at most 0.0072 percent over this frame. This is preflight evidence, not a generated terrain result.\n\n'
    'Validation: 386 local tests pass, zero skips, with Clarabel required. Analytical checks cover physical support, excluded-cell isolation, exact defaults, preserved controls, connected kernels, checkpoint resume and real-unit refusal. '
    'The first fixture failure is retained and charged. Full-size working-set/publication costs and real receiving bindings remain unresolved; generation, auxiliary-chart and checkpoint guards are unchanged. No new terrain attempt, layout or source acquisition.\n')
(O/'PR_BODY.md').write_text(body,encoding='utf-8')
code=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/district_descriptors_v4.py','ChatGPT/world_model/tests/test_metric_initialization.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v139.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v139.py','v3_new_world/modeling/scripts/_s12_patchers/plains_metric_initialization_v139.inc']+[
    'v3_new_world/modeling/scripts/_scratch/'+n for n in ('run_metric_initialization_20261112.ps1','check_metric_initialization_20261112.py',
        'diagnose_metric_headroom_20261112.py','verify_metric_headroom_20261112.py','close_metric_initialization_20261112.py')]
files={R/x for x in docs+code}|{record}
for folder in (D,O):files.update(x for x in folder.rglob('*') if x.is_file())
entries=[dict(path=str(x),bytes=x.stat().st_size,sha256=sha(x)) for x in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=8,charged_seconds=charged,remaining_seconds=remaining,tests=386,skips=0,
    terrain_attempts_used=0,terrain_attempts_cumulative=14,terrain_attempts_remaining=0,layouts_used=0,layouts_cumulative=126,layouts_remaining=0,
    diagnostic=ident(diagnostic),verification=ident(verification),real_unit_generated=False,scientific_acceptance=False)
for _ in range(16):
    write(record,base+(f'\nCharged {charged:.6f} owned seconds and {charge:,} bytes. Remaining: {remaining:.2f} seconds and {capacity-charge:,} bytes. Eight owners closed; one failed fixture run is retained, followed by corrected and expanded passing checks. No pre-owner failures, terrain attempts or layouts.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=capacity-charge);sr=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory failed to stabilize')
write(sp,sr);assert charge<100000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['metric_initialization_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),next='Bound full carver working set and publication; bind real control/receiving profile before requesting one real attempt and layout.')
j['qualification_round_20261110']['next']=j['metric_initialization_checkpoint_20261112']['next'];j['status']='METRIC_COMPONENT_INTEGRATED_REAL_HEADROOM_VERIFIED_SCALE_BINDING_PENDING';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))

