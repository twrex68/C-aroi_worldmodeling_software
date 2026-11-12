"""Close the bounded component round with exact owner/output accounting.
REUSE CHECK: descriptor closure's compare-and-swap ledger, immutable backups
and fixed-point byte inventory; only this round's receipts are reconciled.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,os,shutil

R=Path(__file__).resolve().parents[4]
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'carver_component_checkpoint_20261112'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def publish(p,raw):
    t=p.with_name(p.name+'.carver-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,obj):
    old=p.read_bytes() if p.exists() else b''
    s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())

lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
start_seconds,start_bytes=1897.64,5091038257
assert len(j['owners'])==802 and cl['owned_seconds_remaining']==start_seconds
assert cl['new_output_bytes_remaining']==start_bytes and cl['comparison_layouts_remaining']==0
assert j['candidate_attempts_used']==7
paths=sorted((B/'dcp12').glob('*_owner.result.json'));assert len(paths)==9
owners=[]
for p in paths:
    d=read(p);assert d['accounting']['active_processes']==0
    failed=p.name in ('candidate_r1_owner.result.json','candidate_r2_owner.result.json','tests_r1_owner.result.json')
    assert (d['state'],d['exit_code'])==(('WORKER_FAILURE',1) if failed else ('WORKER_EXITED',0)),p
    assert not any(Path(x['result'])==p for x in j['owners'])
    owners.append(dict(result=str(p),seconds=d['elapsed_seconds'],state=d['state'],active_processes=0,
        peak_memory_bytes=d['accounting']['reported_peak_job_memory_bytes']))
charged=sum(x['seconds'] for x in owners);assert charged<750
remaining=round(start_seconds-charged,2)
tests=read(B/'dcp12/tests_r2/out/TESTS.json');assert tests['passed'] and tests['tests_run']==357 and not tests['skipped']
for item in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/item['path'])==item['sha256']
candidate=B/'dcp12/candidate_r3/out/REPORT.json';verified=B/'dcp12/verify_r1/out/REPORT.json'
c,v=read(candidate),read(verified);assert v['passed'] and v['candidate_report_sha256']==sha(candidate)
assert c['status']=='COMPUTED_UNREVIEWED' and not c['scientific_acceptance'] and not c['real_unit_generated']
for rel,h in c['profile']['code'].items():assert sha(R/rel)==h
for item in c['profile']['inputs'].values():assert sha(R/item['path'])==item['sha256']
O.mkdir(exist_ok=False)
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
stamp=datetime.now(timezone.utc).isoformat();record=R/'ChatGPT/world_model/DISTRICT_CARVER_PROTOTYPE_2026-11-12.md'
pointer=('**12 November - opt-in 50 m carver component implemented, real-unit binding pending.** '
    'Plains v130 and chain v64 generate from scalar qualified A1 ranges with explicit manufactured controls; old defaults and terrain pins are unchanged. '
    'One saved 65,536-cell demonstration preserves 1,274 fixed cells and its prescribed channel. Independent raw routing reaches the declared receiving boundary from every cell. '
    'Four descriptors overlap observed bank ranges, but drainage conditioning raises 4,285 cells by up to 35.49 m; this remains unreviewed geometry, not accepted district morphology. '
    'Initial, carved and corrected fields are retained. No real Lishan/Palantine terrain, calibrated physical erosion or novelty acceptance. '
    f'All nine owners are closed, including two pre-generation refusals and a malformed test-probe failure; 357 local tests pass, zero skips. {remaining:.2f} seconds remain. '
    'Attempts 8/14, layouts 123/123, zero available. One component review layout is prepared and awaits a resource allowance; no repeat source-content approval is sought. '
    'Next: inspect the correction and bind the real editable domain, authored course and receiving continuation without promoting locator edges into geography. '
    'Record: ChatGPT/world_model/DISTRICT_CARVER_PROTOTYPE_2026-11-12.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();publish(record,base)
(O/'PR_BODY.md').write_text('The district generator previously had qualified reference measurements but no executable component that consumed them without Earth patches. This adds an opt-in route in the existing plains producer and medium chain: seeded scalar conditioning, existing geometric dissection, explicit drainage conditioning and durable saved stages. Default production holds and previous functions remain unchanged.\n\nThe manufactured 50 m demonstration preserves all fixed controls and its prescribed channel; independent saved-array verification checks every cell, raw outlet reachability and complete measurement support. Four descriptors overlap observed ranges, but filling raises some cells by 35.49 m. The output remains unreviewed geometry, not accepted morphology, novelty or real Lishan/Palantine terrain. Real-unit bindings and the full hydrology/climate/refinement cycle remain open.\n\nValidation: 357 local tests pass, zero skips, under the 300-second cap. Regression coverage includes default hold and opt-in CLI dispatch, bit-exact null behavior, deterministic seeds, fixed-depression refusal, analytical relief scaling, checkpoint resume and changed-input refusal. Failed dispatch launches and the initial malformed test probe are retained and charged. One terrain attempt; no downloads or rendered layouts.\n\nGenerated with Codex.\n',encoding='utf-8')
code=['ChatGPT/world_model/district_carver.py','ChatGPT/world_model/tests/test_district_carver.py',
    'v3_new_world/modeling/scripts/l3_plains_stage_v130.py','v3_new_world/modeling/scripts/c1_s12_medium_chain_v64.py']
extras=['README.md','ChatGPT/world_model/TESTING.md']+[
    'v3_new_world/modeling/scripts/_scratch/'+p for p in ('run_carver_step_20261112.ps1','prepare_carver_20261112.py',
    'capture_carver_chain_20261112.py','verify_carver_20261112.py','render_carver_review_20261112.py')]+[
    'v3_new_world/modeling/scripts/_s12_patchers/'+p for p in ('make_plains_stage_v130.py','make_medium_chain_v64.py')]
files={R/p for p in docs+code+extras}|{record,Path(__file__).resolve()}
for folder in (O,B/'dcp12'):files.update(p for p in folder.rglob('*') if p.is_file())
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json'
summary=dict(written_utc=stamp,owners_charged=len(owners),charged_seconds=charged,remaining_seconds=remaining,
    tests=357,skips=0,test_wall_cap_seconds=300,layouts_used=0,layouts_remaining=0,terrain_attempts_used=1,
    terrain_attempts_cumulative=8,new_downloads=0,candidate=ident(candidate),verification=ident(verified),
    real_unit_generated=False,scientific_acceptance=False,novelty_qualified=False)
size=charge=0
for _ in range(16):
    tail=(f'\nRound compute: {charged:.6f} seconds; new reconciled payload: {charge:,} bytes. '
        f'Remaining: {remaining:.2f} seconds and {start_bytes-charge:,} bytes. All nine owners are closed, including three failures. '
        'The first full suite failed only its malformed CLI help probe; the corrected complete suite passes. '
        'No pre-owner refusal, source acquisition or rendered layout occurred. One saved terrain-component attempt is charged conservatively.\n')
    publish(record,base+tail.encode());e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=start_bytes-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
    se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,kind='district-carver-component',files=entries+[se],inventory_bytes=size,
        new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<200000000
j['owners'].extend(owners);j['new_owned_seconds']+=charged
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2)
al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['candidate_attempts_used']+=1;cl['terrain_attempts_used_cumulative']+=1;cl['terrain_attempts_remaining']-=1
j['carver_component_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),
    candidate=ident(candidate),verification=ident(verified))
j['qualification_round_20261110']['next']='Inspect the saved component correction; bind real-unit edit domain, authored course and receiving continuation. Novelty, morphology and complete feedback cycle remain open.'
j['status']='CARVER_COMPONENT_COMPUTED_UNREVIEWED_REAL_UNIT_UNBOUND';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes']
assert [sha(lp),sha(rp)]==before,'Concurrent ledger change; do not overwrite'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000
save(rp,ret);print(json.dumps(summary,indent=2))
