"""Close full-run planning using the existing CAS/owner/retention protocol."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,math,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'fmp12';O=B/'full_run_plan_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def write(p,raw):
    t=p.with_name(p.name+'.full-plan-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
seconds,capacity=348.27,5002326886
assert len(j['owners'])==881 and cl['owned_seconds_remaining']==seconds and cl['new_output_bytes_remaining']==capacity
assert j['candidate_attempts_used']==14 and cl['comparison_layouts_used_cumulative']==126
assert cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
paths=sorted(D.glob('*_owner.result.json'));assert len(paths)==2
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0 and (d['state'],d['exit_code'])==('WORKER_EXITED',0)
    st=read(Path(d['start_record']));assert d['elapsed_seconds']<=st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
charged=sum(x['seconds'] for x in owners);assert charged<345;remaining=round(seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==392 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
wp=D/'workspace_r1/out/WORKSPACE.json';w=read(wp);owner=read(D/'workspace_r1_owner.result.json')
assert w['passed'] and w['cells']==w['source_cells']==11864181 and w['all_self_neighbors_exact']
assert w['chart_cells']==12306987 and w['maximum_self_distance_m']==0 and not w['terrain_generated']
assert not w['full_carver_measured'] and not w['formal_complete_memory_bound']
for rel,h in w['code'].items():assert sha(R/rel)==h
profile=B/'rss12/prepare_r1/out/PROFILE.json';assert sha(profile)==w['source_profile_sha256']
p=read(profile);controls=B/'rss12/prepare_r1/out/CONTROLS.npz';assert sha(controls)==p['controls_sha256']
assert p['raw_interface_complete'] and p['boundary_receiver_dependencies_fixed']
old=read(B/'dcr12/candidate_r6/out/REPORT.json')['profile']
recipe=dict(seed=old['seed'],context_taper_m=old['context_taper_m'],connectivity=old['connectivity'])
for entry in old['inputs'].values():assert sha(R/entry['path'])==entry['sha256']
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/FULL_RUN_EXECUTION_PLAN_2026-11-12.md'
stages=[('integration_focused',180),('complete_suite',300),('one_candidate',900),('independent_verification',240),('one_layout',60),('retention_reconciliation',60),('diagnosis_no_extra_attempt',60)]
envelope=sum(v for k,v in stages);assert envelope==1800
increase=int(math.ceil((envelope-remaining)/100))*100;assert increase==1600
request=dict(schema='bounded-full-run-proposal-v1',status='AWAITING_AUTHOR_ALLOWANCE',execution_authorized=False,
    world='cearoi',scope='first inland LP-E024 component in the Lishan/Palantine test; not whole sheet or sea continuation',
    metric_frame=p['metric_frame'],main_cells=w['cells'],chart_shape=w['chart_shape'],chart_cells=w['chart_cells'],
    profile=ident(profile),controls=ident(controls),interface_verification=ident(B/'rss12/verify_r1/out/VERIFICATION.json'),
    scalar_measurements=old['inputs']['measurements'],measurement_verification=old['inputs']['verification'],recipe=recipe,
    source_geometry_input=False,earth_patch_inputs=False,complete_author_feature_census=False,complete_sea_connection=False,
    proposal_implementation='versioned existing adapter/producer/descriptor route, checked before one candidate; current guards unchanged',
    worker_memory_bytes=16*1024**3,project_memory_ceiling_unchanged_bytes=32*1024**3,cpu_count=4,numerical_threads=1,
    require_available_host_memory_bytes=24*1024**3,min_free_disk_bytes=64*1024**3,serial_owners=True,
    generation_wall_seconds=900,total_owned_envelope_seconds=envelope,stages=[dict(name=k,max_seconds=v) for k,v in stages],
    current_owned_seconds=remaining,additional_owned_seconds_requested=increase,
    existing_output_reservation_bytes=3000000000,additional_output_bytes_requested=0,
    publication_format='uncompressed NPZ, fixed 16 primitive fields',raw_stage_bytes=68*w['cells'],
    conservative_archive_bytes=68*w['cells']+2*1024**2,journal_blob_cap_bytes=1024**3,generation_logical_output_cap_bytes=2500000000,
    additional_terrain_attempts_requested=1,proposed_cumulative_terrain_attempts=15,automatic_retries=0,
    additional_layouts_requested=1,proposed_cumulative_layouts=127,layout_max_pixels=[5000,4000],layout_max_bytes=30000000,
    native_workspace_witness=ident(wp),observed_workspace_peak_bytes=owner['accounting']['reported_peak_job_memory_bytes'],
    full_run_memory_measured=False,full_run_runtime_measured=False,scientific_acceptance=False)
save(O/'REQUEST.json',request)
pointer=('**12 November - first full-size inland execution plan prepared, allowance pending.** Full-frame native nearest-source work with 3.04 GB caller reserve peaks at 4.42 GB; all 11,864,181 self-neighbors are exact. '
    'The plan includes the 12,306,987-cell physical chart, native floods, descriptor temporaries, file publication, independent readback and one contextual review layout. '
    'Proposed: 16 GiB generation job within the existing 32 GiB ceiling, four CPUs, a 900-second candidate cap, 1,800 total owned seconds and 3 GB from existing output allowance. '
    f'Request +{increase:,} seconds, one terrain attempt and one layout. No new disk, global RAM/CPU, dataset or source-content approval. '
    f'392 local tests pass, zero skips; both owners closed; {remaining:.2f} seconds remain. Attempts stay 14/14 and layouts 126/126. '
    'No generation/profile guard released; this is the first inland LP-E024 test, not whole-sheet or Palan Sea completion. Record: ChatGPT/world_model/FULL_RUN_EXECUTION_PLAN_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed planning checkpoint and exact request\n\n'+pointer+'\n\n'+
    f'The proposed 1,800-second envelope exceeds the reconciled {remaining:.2f}-second balance by {envelope-remaining:.2f} seconds. Request **+{increase:,} owned seconds**, rounded to the next 100 seconds, yielding {remaining+increase:.2f} seconds. Request **one terrain attempt and one review layout**. The existing 3 GB output reservation needs no allowance increase. The request is retained as `evidence/LP_R04_20261025/full_run_plan_checkpoint_20261112/REQUEST.json`; its status is pending, not an approval.\n').encode();write(record,base)
body=('Prepare the bounded first full-size inland LP-E024 execution and review plan for the 50 m Lishan/Palantine test. The previous 3.10 GB estimate excluded native workspace. '
    'A maximum-source full-frame witness with 3.04 GB caller ballast now peaks at 4.42 GB and returns all 11.86 million self-neighbors exactly.\n\n'
    'The plan binds controls and recipe, accounts for the 12.31-million-cell auxiliary chart, native floods, retained arrays, descriptor temporaries, uncompressed publication and failure recovery. '
    'It proposes a 16 GiB worker, 900-second candidate stop, 1,800-second total execution envelope and 3 GB from existing storage. It asks for 1,600 additional seconds, one terrain attempt and one review layout. '
    'No production guard, input terrain, source admission or numerical recipe changed. Whole-sheet/sea continuation, novelty acceptance and climate-driven refinement remain explicit.\n\n'
    'Validation: full-frame workspace witness passed; 392 local tests passed with zero skips and Clarabel required. Both owned jobs are closed and charged. The proposal remains pending author allowance.\n')
(O/'PR_BODY.md').write_text(body,encoding='utf-8')
code=['README.md']+['v3_new_world/modeling/scripts/_scratch/'+n for n in ('probe_full_run_workspace_20261112.py','run_full_run_plan_20261112.ps1','close_full_run_plan_20261112.py')]
files={R/x for x in docs+code}|{record}
for folder in (D,O):files.update(x for x in folder.rglob('*') if x.is_file())
entries=[dict(path=str(x),bytes=x.stat().st_size,sha256=sha(x)) for x in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=2,charged_seconds=charged,remaining_seconds=remaining,tests=392,skips=0,
    terrain_attempts_used=0,terrain_attempts_cumulative=14,terrain_attempts_remaining=0,layouts_used=0,layouts_cumulative=126,layouts_remaining=0,
    workspace=ident(wp),request=ident(O/'REQUEST.json'),real_unit_generated=False,request_approved=False,
    additional_owned_seconds_requested=increase,additional_terrain_attempts_requested=1,additional_layouts_requested=1)
for _ in range(16):
    write(record,base+(f'\nPlanning charged {charged:.6f} owned seconds and {charge:,} bytes. Remaining: {remaining:.2f} seconds and {capacity-charge:,} bytes. No failures, pre-owner numerical launches, terrain attempts or layouts. Production code and existing guards are unchanged.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=capacity-charge);sr=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory failed to stabilize')
write(sp,sr);assert charge<70000000 and capacity-charge>request['existing_output_reservation_bytes']
j['owners'].extend(owners);j['new_owned_seconds']+=charged;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
next_work='Await +1600 owned seconds, one terrain attempt and one review layout for the concrete first inland full-frame execution plan; then implement/check its scoped profile and run once.'
j['full_run_plan_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),request=str(O/'REQUEST.json'),request_approved=False,next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']='FULL_SIZE_INLAND_PLAN_PREPARED_ALLOWANCE_PENDING';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
