"""Reconcile the single authorized inland attempt and inspected review layout.

Metadata-only closure uses the established owner/CAS/retention protocol.
Large arrays stay local; their identities and all failed owners remain recorded.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
D=B/'lp5012';O=B/'inland_50m_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def write(p,raw):
    t=p.with_name(p.name+'.inland-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,value,crlf=False):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(value,indent=2,ensure_ascii=False)+'\n').encode()
    if crlf or b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
seconds,capacity=1820.81,4999107360
assert len(j['owners'])==883 and cl['owned_seconds_remaining']==seconds and cl['new_output_bytes_remaining']==capacity
assert j['candidate_attempts_used']==15 and cl['comparison_layouts_used_cumulative']==127
assert cl['terrain_attempts_remaining']==cl['comparison_layouts_remaining']==0
starts=sorted(D.glob('*_owner.start.json'));paths=sorted(D.glob('*_owner.result.json'))
assert len(starts)==len(paths) and len(paths)>=9
owners=[]
for p in paths:
    v=read(p);assert v['accounting']['active_processes']==0
    st=read(Path(v['start_record']));assert v['elapsed_seconds']<=st['limits']['wall_seconds']+2
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],
        active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
charged=sum(x['seconds'] for x in owners);assert charged<1800;remaining=round(seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==394 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
candidate=D/'candidate_r1/out/REPORT.json';state=read(candidate)
render=D/'render_r1/out/RENDER.json';rendered=read(render);plate=D/'render_r1/out/REVIEW.png'
assert sha(plate)==rendered['image_sha256'] and rendered['candidate_report_sha256']==sha(candidate)
vp=next(p for p in D.glob('verify_*/out/VERIFICATION.json') if sha(p)==rendered['verification_sha256'])
v=read(vp);assert v['verification_passed'] and v['candidate_report_sha256']==sha(candidate)
assert not v['candidate_drainage_pass'] and v['raw_interior_pits']==121671
for rel,digest in state['profile']['code'].items():assert sha(R/rel)==digest
visual=D/'render_r1/out/VISUAL_REVIEW.md';assert visual.is_file()
O.mkdir(exist_ok=False)
for i,path in enumerate((lp,rp)):shutil.copy2(path,O/f'before_{i}_{path.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/INLAND_50M_TEST_2026-11-12.md'
pointer=('**12 November - first full-size inland 50 m test inspected, drainage failed.** '
    'One 11,864,181-cell candidate completed in 178.20 seconds with a 3.18 GB job peak. '
    f"Independent saved-array verification preserves all 292,993 fixed cells and all 5,318 incoming/4,436 outgoing crossings, but {v['raw_interior_pits']:,} interior sinks leave {v['unconnected_cells']:,} cells unconnected to the witnessed boundary. "
    'Maximum final cut is 60.26 m with no final raises; initial adjustment is separate. Four scalar ranges pass, which does not qualify drainage, morphology or novelty. '
    f'One diagnostic layout is inspected; all {len(owners)} owners are closed and charged, including retained failures. 394 local tests pass, zero skips; {remaining:.2f} seconds remain. '
    'Attempts 15/15 and layouts 127/127, zero available. Diagnose this retained candidate before proposing a bounded repair; no automatic second terrain or replacement layout. '
    'Record: ChatGPT/world_model/INLAND_50M_TEST_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    path=R/rel;raw=path.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(path,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed resource checkpoint\n\n'+pointer+'\n').encode()
code=['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/district_carver.py',
      'ChatGPT/world_model/district_descriptors_v5.py','ChatGPT/world_model/tests/test_inland_execution.py',
      'v3_new_world/modeling/scripts/l3_plains_stage_v141.py','v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v141.py']
files={R/x for x in docs+code}|{record}
files.update((R/'v3_new_world/modeling/scripts/_scratch').glob('*inland_50m_20261112*'))
for folder in (D,O,B/'inland_50m_approval_20261112'):files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=len(owners),charged_seconds=charged,remaining_seconds=remaining,
    failed_owners=[x for x in owners if x['exit_code']!=0],tests=394,skips=0,
    terrain_attempts_used=1,terrain_attempts_cumulative=15,terrain_attempts_remaining=0,layouts_used=1,layouts_cumulative=127,layouts_remaining=0,
    candidate=ident(candidate),verification=ident(vp),render=ident(render),plate=ident(plate),visual_review=ident(visual),
    real_unit_generated=True,candidate_drainage_pass=False,raw_interior_pits=v['raw_interior_pits'],unconnected_cells=v['unconnected_cells'],
    scientific_acceptance=False,novelty_qualified=False,complete_sea_connection=False)
for _ in range(16):
    write(record,base+(f'\nCharged {charged:.6f} owned seconds and {charge:,} retained bytes. Remaining: **{remaining:.2f} seconds and {capacity-charge:,} bytes**. Attempts and layouts are exhausted. All failed owners, original scripts and accepted inputs are retained. No additional source, memory, CPU or disk allowance is requested. A further terrain attempt and any further review layout would need explicit new allowances after a concrete repair proposal.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=capacity-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],
        inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory failed to stabilize')
write(sp,sr);assert charge<3000000000 and ret['new_payload_bytes_since_audit']+charge<50000000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
next_work='Diagnose retained full-size drainage failure and visible landform defects; prepare a bounded repair before requesting any second terrain attempt or layout. No additional A1 acquisition indicated.'
j['inland_50m_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']='INLAND_50M_GENERATED_VERIFIED_DRAINAGE_FAILED_REVIEWED';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
# Restore the authoritative ledger's pre-approval CRLF convention after claims.
save(lp,j,crlf=b'\r\n' in (B/'inland_50m_approval_20261112/before_ledger.json').read_bytes())
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
