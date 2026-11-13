"""Reconcile this bounded round using the existing CAS/receipt/retention protocol."""
from pathlib import Path
from datetime import datetime,timezone
import ast,hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';D=B/'rss12';O=B/'receiving_stencil_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))

def write(p,raw):
    t=p.with_name(p.name+'.receiving-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)

def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())

lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
seconds,capacity=533.83,5055166025
assert len(j['owners'])==870 and cl['owned_seconds_remaining']==seconds and cl['new_output_bytes_remaining']==capacity
assert j['candidate_attempts_used']==14 and cl['comparison_layouts_used_cumulative']==126
assert cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
paths=sorted(D.glob('*_owner.result.json'));assert len(paths)==11
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0
    expected=('WORKER_FAILURE',1) if p.name in ('memory_r1_owner.result.json','memory_r2_owner.result.json') else ('WORKER_EXITED',0)
    assert (d['state'],d['exit_code'])==expected
    st=read(Path(d['start_record']));assert d['elapsed_seconds']<=st['limits']['wall_seconds']+1
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
for prefix,cap in (('focused_',45),('memory_',60)):
    assert sum(x['seconds'] for x in owners if Path(x['result']).name.startswith(prefix))<cap
assert sum(x['seconds'] for x in owners if Path(x['result']).name.startswith(('cost_','publish_')))<60
charged=sum(x['seconds'] for x in owners);assert charged<seconds;remaining=round(seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==392 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
assert sha(R/'ChatGPT/world_model/tests/test_receiving_stencil_scaling.py')==read(D/'focused_r2/out/TESTS.json')['test_sha256']
profile,verification,cost,publication,memory=[D/p for p in ('prepare_r1/out/PROFILE.json','verify_r1/out/VERIFICATION.json','cost_r1/out/COST.json','publish_r1/out/PUBLICATION.json','memory_r3/out/MEMORY.json')]
p,v,c,u,m=map(read,(profile,verification,cost,publication,memory))
assert v['passed'] and v['checked_cells']==11864181 and not v['production_authorized']
assert v['incoming_stencils_complete'] and v['boundary_receiver_dependencies_fixed']
assert v['profile_sha256']==c['profile_sha256']==u['profile_sha256']==sha(profile)
assert v['controls_sha256']==c['controls_sha256']==p['controls_sha256']==sha(D/'prepare_r1/out/CONTROLS.npz')
assert c['passed'] and c['all_roots_identical'] and not c['terrain_generated']
assert u['passed'] and u['all_saved_values_exact'] and not u['terrain_generated']
assert not m['complete_memory_upper_bound'] and not m['terrain_candidate_saved'] and not m['production_guard_relaxed']
blob=D/'publish_r1/out/journal'/u['blob']['path'];assert sha(blob)==u['blob']['sha256'] and blob.stat().st_size==u['blob']['bytes']
for rel,h in p['code'].items():
    path=D/'adapter_interface_snapshot.py' if rel=='ChatGPT/world_model/district_carver.py' else R/rel
    assert sha(path)==h,rel
for report in (c,u,m):
    for rel,h in report['code'].items():assert sha(R/rel)==h,rel
for entry in p['inputs'].values():assert sha(R/entry['path'])==entry['sha256']
def function(path,name):
    return next(ast.dump(n) for n in ast.parse(path.read_text(encoding='utf-8')).body if isinstance(n,ast.FunctionDef) and n.name==name)
assert function(D/'adapter_interface_snapshot.py','prepare_metric_control_interface')==function(R/'ChatGPT/world_model/district_carver.py','prepare_metric_control_interface')
audit=R/'v3_new_world/modeling/scripts/_scratch/measure_carver_liveness_20261112.py'
blank_normalized=lambda path:'\n'.join(line if line.strip() else '' for line in path.read_text(encoding='utf-8').splitlines())
# One blank line is inside a docstring, so AST text differs too. Check the
# precise intended change instead of claiming full AST identity.
assert blank_normalized(audit)==blank_normalized(D/'memory_probe_r3.py')
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/RECEIVING_STENCIL_AND_SCALING_2026-11-12.md'
pointer=('**12 November - complete local receiving stencils and file publication verified.** A two-cell halo independently checks all 11,864,181 unchanged controls and retains the 5,318 incoming and 4,436 outgoing edges; the fixed collar closes every boundary receiver dependency. '
    'Plains v140 uses identical compiled receiving roots, measured 6.61 times faster for this operation. The metric adapter publishes through the existing journal from an owned file, with interruption/hash/readback checks and unchanged caps. '
    'A full-frame unchanged height field is published exactly. Retained stages need 806,764,308 raw bytes; analytical array tracing projects 3.10 GB before native workspace, not a full memory bound. '
    f'392 local tests pass, zero skips; eleven owners closed, including two retained diagnostic failures. {remaining:.2f} owned seconds remain. Attempts 14/14 and layouts 126/126, zero available. '
    'No real terrain generated or guard widened. Finish the complete working-set/execution plan before requesting a real attempt and layout. Record: ChatGPT/world_model/RECEIVING_STENCIL_AND_SCALING_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();write(record,base)
body=('The one-cell exterior witness could misclassify incoming flow because outward neighbors were missing. Two-cell witnesses now cover complete D8 stencils, with a regression reproducing the original defect and a fixed-collar dependency check. '
    'Independent checks cover every unchanged control cell and retain all 5,318 incoming and 4,436 outgoing edges.\n\n'
    'Plains v140 reuses the compiled routing kernels with identical receiving roots, measured 6.61 times faster on 11.86 million controls. The metric adapter extends the existing checkpoint journal with streamed file publication, preserving byte-route compatibility, recovery, readback and all size limits. '
    'A 47.46 MB unchanged full-frame field passes publication and exact readback.\n\n'
    'Validation: 392 local tests pass, zero skips, with Clarabel required. Tests cover clipped incoming stencils, fixed boundary dependencies, exact producer compatibility, invalid/cyclic graphs, interrupted publication, mutation, corrupt blobs, size boundaries and adapter resume. '
    'The memory audit and both failed diagnostic probes are retained and charged. Its 3.10 GB array projection excludes native workspace and is not a full execution bound. '
    'No real terrain, new layout, source acquisition or guard expansion. Complete the full working-set/profile plan before requesting a real attempt and review layout.\n')
(O/'PR_BODY.md').write_text(body,encoding='utf-8')
code=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/district_carver.py','ChatGPT/world_model/checkpoint_v2.py','ChatGPT/world_model/tests/test_receiving_stencil_scaling.py','ChatGPT/world_model/tests/test_checkpoint_file.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v140.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v140.py']+[
    'v3_new_world/modeling/scripts/_scratch/'+n for n in ('run_receiving_stencil_20261112.ps1','check_receiving_stencil_20261112.py',
        'prepare_metric_controls_20261112_v2.py','verify_metric_controls_20261112_v2.py','measure_receiving_roots_20261112.py','measure_file_checkpoint_20261112.py','measure_carver_liveness_20261112.py','close_receiving_stencil_20261112.py')]
files={R/x for x in docs+code}|{record}
for folder in (D,O):files.update(x for x in folder.rglob('*') if x.is_file())
entries=[dict(path=str(x),bytes=x.stat().st_size,sha256=sha(x)) for x in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=11,charged_seconds=charged,remaining_seconds=remaining,tests=392,skips=0,
    terrain_attempts_used=0,terrain_attempts_cumulative=14,terrain_attempts_remaining=0,layouts_used=0,layouts_cumulative=126,layouts_remaining=0,
    profile=ident(profile),verification=ident(verification),root_cost=ident(cost),publication=ident(publication),memory=ident(memory),
    successful_memory_source=ident(D/'memory_probe_r3.py'),current_memory_source=ident(audit),memory_source_blank_line_equivalent=True,
    real_unit_generated=False,full_memory_bound_established=False,scientific_acceptance=False)
for _ in range(16):
    write(record,base+(f'\nCharged {charged:.6f} owned seconds and {charge:,} bytes. Remaining: {remaining:.2f} seconds and {capacity-charge:,} bytes. Eleven owners closed; both failed memory probes remain retained. No pre-owner failures, terrain attempts or layouts.\n').encode())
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
next_work='Complete native/temporary working-set and execution profile within standing limits, then request one real inland attempt and review layout; no further A1 acquisition.'
j['receiving_stencil_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']='COMPLETE_LOCAL_INTERFACES_AND_FILE_PUBLICATION_VERIFIED_FULL_SCALE_PENDING';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
