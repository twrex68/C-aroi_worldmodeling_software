"""Reconcile metric integration; reuse prior CAS/receipt/retention protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'mri12';O=B/'metric_integration_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))

def write(p,raw):
    t=p.with_name(p.name+'.metric-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)

def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())

lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
seconds,capacity=1060.03,5065275346
assert len(j['owners'])==853 and cl['owned_seconds_remaining']==seconds and cl['new_output_bytes_remaining']==capacity
assert j['candidate_attempts_used']==14 and cl['comparison_layouts_used_cumulative']==126
assert cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
paths=sorted(D.glob('*_owner.result.json'));assert len(paths)==9
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0
    expected={'focused_r1_owner.result.json':('WORKER_FAILURE',1),'prepare_r1_owner.result.json':('TIME_LIMIT',124)}.get(p.name,('WORKER_EXITED',0))
    assert (d['state'],d['exit_code'])==expected
    st=read(Path(d['start_record']));assert d['elapsed_seconds']<=st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
charged=sum(x['seconds'] for x in owners);assert charged<810;remaining=round(seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==379 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
for i in (1,2,3):assert sha(D/f'test_metric_carver_r{i}.py')==read(D/f'focused_r{i}/out/TESTS.json')['test_sha256']
profile=D/'prepare_r2/out/PROFILE.json';verification=D/'verify_r1/out/VERIFICATION.json';p,v=read(profile),read(verification)
assert v['passed'] and v['profile_sha256']==sha(profile) and v['checked_cells']==11864181
assert sha(profile.with_name('CONTROLS.npz'))==p['controls_sha256']==v['controls_sha256']
for rel,h in p['code'].items():assert sha(R/rel)==h
assert not p['execution_ready'] and not p['real_unit_generated'] and p['raw_interface_complete']
old=read(B/'dcr12/candidate_r6/out/REPORT.json')['profile']['code']['ChatGPT/world_model/district_carver.py']
assert sha(D/'adapter_before.py')==old
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/METRIC_RECEIVING_INTEGRATION_2026-11-12.md'
pointer=('**12 November - metric repair and real receiving interfaces verified.** Plains v137/v138 adds registered latitude-dependent cut-only repair, spherical channel widths and area-weighted volumes with exact scalar defaults. '
    'The existing adapter prepares a 1 km numerical collar and preserves the accepted anchor; 5,318 incoming and 4,436 outgoing edges are independently verified, and all 11,864,181 unchanged cells reach witnessed ports. '
    'The edit/context masks remain a proposal; ports are not authored outlets and local continuation is not complete fine receiving banks or Palan Sea access. '
    'Initialization/dissection and final descriptors still need variable-metric integration, so the profile refuses terrain execution and the 262,144-cell generation cap remains. '
    f'Nine owners closed, including a retained fixture failure and a 120-second preparation timeout; 379 local tests pass, zero skips; {remaining:.2f} seconds remain. Attempts stay 14/14 and layouts 126/126. '
    'Record: ChatGPT/world_model/METRIC_RECEIVING_INTEGRATION_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();write(record,base)
body=('The component assumed square pixels for connectivity repair and had no witnessed real-frame boundary contract. '
    'This adds an optional registered spherical metric to the existing repair: physical edge lengths, spherical channel-width distances and area-weighted cut volumes. Scalar outputs and inherited functions remain exact. '
    'The existing adapter now prepares separate authored/edit/context controls and incoming/outgoing witnesses without generating terrain.\n\n'
    'The real 11.86-million-cell preparation preserves the pilot anchor and records 5,318 incoming and 4,436 outgoing edges. Independent saved readback reconstructs the halo, checks every context cell and recomputes all receivers; every cell reaches a witnessed exit. '
    'A generic boundary-distance search timed out after 120 seconds; the retained successor uses exact rectangular-edge geometry and completed in 10.114 seconds at a 1.17 GB peak. The failed fixture and timeout are preserved and charged.\n\n'
    'Validation: 379 local tests pass, zero skips, with required Clarabel. Analytical checks cover unequal spacing, spherical widths, split geometry, area-weighted volume, fixed controls, exact legacy behavior and preparation-profile refusal. '
    'Initialization, initial dissection and final descriptors still require metric integration; real terrain execution and the component cell guard remain held. No terrain attempt, layout, source acquisition or resource increase.\n')
(O/'PR_BODY.md').write_text(body,encoding='utf-8')
code=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_metric_carver.py']+[
    f'v3_new_world/modeling/scripts/l3_plains_stage_v{i}.py' for i in (137,138)]+[
    f'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v{i}.py' for i in (137,138)]+[
    'v3_new_world/modeling/scripts/_scratch/'+n for n in ('run_metric_integration_20261112.ps1','check_metric_integration_20261112.py',
        'prepare_metric_controls_20261112.py','verify_metric_controls_20261112.py','close_metric_integration_20261112.py')]
files={R/x for x in docs+code}|{record}
for folder in (D,O):files.update(x for x in folder.rglob('*') if x.is_file())
entries=[dict(path=str(x),bytes=x.stat().st_size,sha256=sha(x)) for x in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=9,charged_seconds=charged,remaining_seconds=remaining,tests=379,skips=0,
    terrain_attempts_used=0,terrain_attempts_cumulative=14,terrain_attempts_remaining=0,layouts_used=0,layouts_cumulative=126,layouts_remaining=0,
    profile=ident(profile),verification=ident(verification),real_unit_generated=False,scientific_acceptance=False)
for _ in range(16):
    write(record,base+(f'\nCharged {charged:.6f} owned seconds and {charge:,} bytes. Remaining: {remaining:.2f} seconds and {capacity-charge:,} bytes. Nine owners closed; retained failures are the corrected test fixture and stopped generic collar search. No pre-owner failures, terrain attempts or layouts.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=capacity-charge);sr=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory failed to stabilize')
write(sp,sr);assert charge<180000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['metric_integration_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),next='Integrate metric initialization/dissection and descriptor support; measure the complete carver before requesting a real attempt and layout.')
j['qualification_round_20261110']['next']=j['metric_integration_checkpoint_20261112']['next'];j['status']='METRIC_REPAIR_AND_REAL_INTERFACES_VERIFIED_INITIALIZATION_PENDING';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
