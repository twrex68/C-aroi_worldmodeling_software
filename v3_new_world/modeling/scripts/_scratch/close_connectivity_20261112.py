"""Close the bounded repair using the existing receipt/CAS/inventory protocol.
REUSE CHECK: close_carver_component_20261112.py; immutable backups, exact owner
charges and fixed-point payload accounting. No terrain or source modification.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
D=B/'dcr12';O=B/'connectivity_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def write(p,raw):
    t=p.with_name(p.name+'.connectivity-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,d):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(d,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
start_seconds,start_bytes=1598.90,5085696818
assert len(j['owners'])==812 and cl['owned_seconds_remaining']==start_seconds
assert cl['new_output_bytes_remaining']==start_bytes and cl['comparison_layouts_remaining']==0
assert j['candidate_attempts_used']==8 and cl['comparison_layouts_used_cumulative']==124
paths=sorted(D.glob('*_owner.result.json'));assert len(paths)==22
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0
    failed=p.name in ('focused_r4_owner.result.json','focused_r5_owner.result.json')
    assert (d['state'],d['exit_code'])==(('WORKER_FAILURE',1) if failed else ('WORKER_EXITED',0)),p
    assert not any(Path(x['result'])==p for x in j['owners'])
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,
        peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
charged=sum(x['seconds'] for x in owners);assert charged<750
for prefix,cap in [('candidate',180),('focused',120),('tests',300),('verify',90)]:
    assert sum(x['seconds'] for x in owners if Path(x['result']).name.startswith(prefix))<=cap
assert sum(x['seconds'] for x in owners if not Path(x['result']).name.startswith(('candidate','focused','tests','verify')))<=60
remaining=round(start_seconds-charged,2)
tests=read(D/'tests_r1/out/TESTS.json');assert tests['passed'] and tests['tests_run']==368 and not tests['skipped']
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
candidates=[]
for i in range(1,5):
    path=D/f'candidate_r{i}/out/REPORT.json';c=read(path)
    assert c['status']==('COMPUTED_UNREVIEWED' if i==4 else 'COMPUTED_FAILED_DIAGNOSTICS')
    assert not c['scientific_acceptance'] and not c['real_unit_generated']
    for rel,h in c['profile']['code'].items():
        f=D/f'adapter_candidate_r{i}.py' if i<4 and rel=='ChatGPT/world_model/district_carver.py' else R/rel
        assert sha(f)==h,(i,rel)
    for item in c['profile']['inputs'].values():assert sha(R/item['path'])==item['sha256']
    candidates.append(dict(identity=ident(path),status=c['status'],raw_pits=c['generation']['raw_interior_terminals']))
candidate=D/'candidate_r4/out/REPORT.json';verified=D/'verify_r2/out/REPORT.json';v=read(verified)
assert v['verification_passed'] and v['candidate_drainage_pass'] and v['candidate_report_sha256']==sha(candidate)
O.mkdir(exist_ok=False)
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/DISTRICT_CONNECTIVITY_REPAIR_2026-11-12.md'
pointer=('**12 November - cut-only component connectivity verified; visual review pending.** '
    'Plains v134 and drainage integrity v16 correct receiving-infeasible initialization and premature endpoint refusal through the existing v64 component route. '
    'The fourth saved manufactured 50 m candidate independently drains all 65,536 cells to the declared boundary, preserves all 1,274 fixed cells and raises none; maximum additional cut 4.52 m. '
    'Noise amplitude is explicitly reduced from 17.987 m to 3.156 m; four descriptor comparisons overlap reference ranges. This is not accepted district morphology, novelty or physical erosion. '
    f'All 22 owners closed, including two retained test-fixture failures; 368 local tests pass with zero skips. {remaining:.2f} seconds remain. '
    'Four saved attempts charged, cumulative 12/14; layouts remain 124/124, zero available. One concrete comparison layout awaits an allowance; no further terrain candidate is planned in this round. '
    'Real Lishan/Palantine domain/course/receiving bindings remain open; default production holds and source/terrain pins are unchanged. '
    'Record: ChatGPT/world_model/DISTRICT_CONNECTIVITY_REPAIR_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n\nThe inherited 4 km breach bound counts cumulative segments requiring more than 2 m of cutting, as in the existing kernel; it is not a bound on every shallow routing segment. The declared grade parameter is a ceiling for adaptive traces, with a separate float32 representability floor. No physical erosion rate is inferred.\n').encode();write(record,base)
(O/'PR_BODY.md').write_text('The manufactured district carver previously filled depressions by up to 35.49 m, creating comb-like drainage. This opt-in correction bounds initialization and incision against fixed receiving heights, then reuses protected bounded breaching with no raising. Endpoint search now continues past editable points whose drop cannot survive retained precision. Existing producer versions, default routes, source qualifications and historical terrain pins are preserved.\n\nIndependent verification of the latest 50 m component finds zero pits, all 65,536 cells reaching declared outlets and all 1,274 fixed cells unchanged. Additional connectivity cuts reach 4.52 m. Initialization amplitude drops explicitly from 17.987 m to 3.156 m for feasibility; four descriptor comparisons overlap reference ranges. This remains unreviewed morphology, not calibrated erosion, novelty acceptance or real Lishan/Palantine terrain. The comparison renderer is prepared; its additional layout allowance is pending.\n\nValidation: 368 local tests pass, zero skips, under the 300-second cap. Regressions cover cut-only/fixed-height bounds, impossible receiving budgets, unchanged defaults, the premature endpoint failure, deterministic behavior and resume. Independent readback checks saved raw routing and complete descriptor support. Three failed terrain candidates and two test-fixture failures remain retained and charged. Four terrain attempts in this round; no downloads or installations.\n\nGenerated with Codex.\n',encoding='utf-8')
code=['ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_district_connectivity.py']+[
    f'v3_new_world/modeling/scripts/l3_plains_stage_v{i}.py' for i in range(131,135)]+[
    f'v3_new_world/modeling/scripts/l3_drainage_integrity_v{i}.py' for i in (15,16)]
extras=['README.md','ChatGPT/world_model/TESTING.md']+[
    'v3_new_world/modeling/scripts/_scratch/'+p for p in ('run_connectivity_step_20261112.ps1','prepare_connectivity_20261112.py',
    'diagnose_connectivity_20261112.py','diagnose_breach_refusals_20261112.py','diagnose_remaining_pit_20261112.py',
    'focused_connectivity_20261112.py','verify_connectivity_20261112.py','render_connectivity_review_20261112.py')]+[
    f'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v{i}.py' for i in range(131,135)]+[
    f'v3_new_world/modeling/scripts/_s12_patchers/make_drainage_integrity_v{i}.py' for i in (15,16)]
files={R/p for p in docs+code+extras}|{record,Path(__file__).resolve()}
for folder in (O,D):files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=len(owners),charged_seconds=charged,remaining_seconds=remaining,
    tests=368,skips=0,test_wall_cap_seconds=300,layouts_used=0,layouts_remaining=0,terrain_attempts_used=4,
    terrain_attempts_cumulative=12,new_downloads=0,candidates=candidates,verification=ident(verified),
    real_unit_generated=False,scientific_acceptance=False,novelty_qualified=False)
for _ in range(16):
    write(record,base+(f'\nRound compute: {charged:.6f} seconds; reconciled additional payload: {charge:,} bytes. Remaining: {remaining:.2f} seconds and {start_bytes-charge:,} bytes. All 22 owners are closed; no pre-owner execution failure. Full suite passes 368 tests with zero skips. No new layout or acquisition occurred.\n').encode())
    e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=start_bytes-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
    total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())],
        inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,sr);assert charge<100000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']+=4;cl['terrain_attempts_used_cumulative']+=4;cl['terrain_attempts_remaining']-=4
j['connectivity_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),candidate=ident(candidate),verification=ident(verified))
j['qualification_round_20261110']['next']='Render and inspect the prepared connectivity comparison after its layout allowance; bind real-unit controls separately. No further candidate this round.'
j['status']='CARVER_CONNECTIVITY_VERIFIED_VISUAL_PENDING_REAL_UNIT_UNBOUND';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];assert [sha(lp),sha(rp)]==before,'Concurrent ledger change'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret);print(json.dumps(summary,indent=2))
