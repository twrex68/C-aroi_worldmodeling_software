"""Close the bounded proof pass and preserve all corrected evidence and charges."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
 tmp=p.with_name(p.name+'.fpclose.tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,v):
 old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
 write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1057 and cl['owned_seconds_remaining']==281.33 and cl['new_output_bytes_remaining']==3107648409
assert cl['comparison_layouts_used_cumulative']==193 and cl['comparison_layouts_remaining']==0 and j['candidate_attempts_used']==15
assert al['comparison_layouts_cumulative_ceiling']==153 and ret['new_payload_bytes_since_audit']==139683848
attp=R/'ChatGPT/world_model/attestations/20261113_fp13_local.json';att=read(attp)
assert att['passed'] and att['tests_run']==399 and not att['full_suite_rerun'] and att['evidence_only_carry_forward']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(R/'ChatGPT/world_model/evidence/fr13/TEST_INPUTS_BEFORE_R2.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
review=read(D/'SCIENTIFIC_REVIEW.json')
for f in review['files']:assert sha(R/f['path'])==f['sha256'],f['path']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
 v=read(p);assert v['accounting']['active_processes']==0 and not any(x.get('result')==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
  peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_feasible_drainage_and_fan_windows'))
assert len(owners)==len(ctl['jobs'])==11 and sum(x['exit_code']!=0 for x in owners)==1 and ctl['unowned_failed_launch_seconds']==0
owned=sum(x['seconds'] for x in owners);assert owned<ctl['reservation_owned_seconds'];remaining=round(ctl['starting_owned_seconds']-owned,2);assert remaining==231.30
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
 v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
 job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='FEASIBLE_FAMILY_AND_CONTEXT_WINDOWS_VERIFIED_INTEGRATION_ALLOWANCE_PENDING'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=owned,owned_seconds_remaining=remaining,
 new_layouts=0,new_terrain_attempts=0,tests_passed_carried_forward=399,tests_skipped=0,full_suite_rerun=False,
 retained_failed_owners=1,corrected_provisional_reports=2,qualified_complete_context_windows=5,partial_context_windows=1,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work='Pending +200 seconds for the prepared 400-second opt-in construction integration, independent checks and fresh 300-second local suite. No terrain attempt, layout or new elevation requested. Five Death Valley windows are limited context measurements; parent/D11 core qualification remains open.'
record=R/'ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md';base=record.read_bytes().split(b'\nWall-clock: pending')[0]
assert hashlib.sha256(base).hexdigest()==review['scientific_record_prefix_sha256']
pointer=('**13 November - feasible drainage family proved; five Death Valley context windows qualified.** '
 'The graded analytic construction preserves fixed controls, drains every cell and bounds cuts without final raises; it retains 80.74 percent of requested perturbation RMS in that fixture. '
 'All 11,864,181 unchanged real control cells have nonempty intervals and all 11,571,188 editable cells have positive width. Independent spherical receiver/length and height-ordered checks pass; no real field is selected or generated. '
 '224,521 fixed-to-fixed edges are below the global 0.005 target, so positive local grades remain explicit. Earlier metre/kilometre diagnostics are retained and superseded. '
 'Six dated windows are inspected: W2-W6 qualify only for relative mixed landscape-context comparison; W1 excludes 63 cells and remains partial. Total usable context is 5.8425 km2, not six examples or a D11 bank. '
 'All 2,400 cells, 630,177 crop pixels and 10,109 complete segments verify. A float32 report-range discrepancy is corrected without altering elevation. '
 'Eleven owners closed, including the retained verifier failure. The 399-test zero-skip pass is carried forward after all 10,936 input identities and the file set match; no fresh suite or production-code change. '
 f'{remaining:.2f} owned seconds remain. Attempts15/15, layouts193/allowance153 and manifestv6 unchanged; historical40 overrun preserved. '
 'A concrete 400-second integration pass requests +200 seconds, using 100 MB existing storage and no terrain/layout/elevation; pending and uncredited. '
 'Record: ChatGPT/world_model/FEASIBLE_DRAINAGE_AND_FAN_WINDOWS_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
 write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=11,retained_failed_owners=1,corrected_provisional_reports=2,
 wall_seconds_since_reservation=wall,owned_seconds_charged=owned,advisory_seconds_charged=0,total_processing_seconds_charged=owned,
 unowned_failed_launch_seconds=0,remaining_seconds=remaining,tests_carried_forward=399,skips=0,full_suite_rerun=False,
 local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),new_layouts=0,new_terrain_attempts=0,
 qualified_complete_context_windows=5,partial_context_windows=1,source_admissions=0,newly_qualified_banks=0,
 production_manifest_unchanged=True,full_lp_plate_held=True,prior_retention_audit_preserved=True,reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
 tail=(f'\n## Closed validation and resources\n\nAll eleven owners are closed, including one retained verifier failure. The corrected metric proof and window measurements pass independent checks. '
  'The [local attestation](attestations/20261113_fp13_local.json) carries forward 399 passing Windows tests with zero skips after checking all 10,936 input identities and the exact file set. No fresh suite or hosted CI. '
  f'**{remaining:.2f} processing seconds and {capacity-charge:,} output bytes remain.** The separate +200-second integration proposal is pending and uncredited. '
  'Attempts15/15; layouts193/allowance153 preserve the historical40 overrun. No files deleted or moved, no new download, real terrain or styled layout.\n\n'
  f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\n'
  f'Compute and disk consumed: {owned:.9f} owned seconds; {charge:,} conservatively inventoried bytes.\n'
  f'Files inventoried: {len(entries)+2}, including retained corrections, raw inspection crops and shared metadata.\n'
  'Product value: the two diagnosed drainage defects now have a proved construction route; five windows supply bounded context evidence without being miscounted as a bank. Production integration and morphology remain open.\n')
 write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
 raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(v['bytes'] for v in entries)+len(raw)+size
 save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
  inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
 actual=ip.stat().st_size
 if actual==size and total==charge:break
 size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<ctl['reservation_output_bytes'] and charge<capacity
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['feasible_drainage_and_fan_windows_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
 written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
