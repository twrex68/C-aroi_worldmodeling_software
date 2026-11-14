"""Administrative ledger close with explicit retained failures and retention audit baseline."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
 temp=p.with_name(p.name+'.dqclose.tmp')
 with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(temp,p)
def save(p,v):
 old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
 if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
 write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json');lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1010 and cl['owned_seconds_remaining']==641.57 and cl['new_output_bytes_remaining']==3610235380
assert cl['comparison_layouts_used_cumulative']==192 and cl['comparison_layouts_remaining']==1 and al['comparison_layouts_cumulative_ceiling']==153 and j['candidate_attempts_used']==15
assert ctl['layout_permit']['state']=='unclaimed'
attp=R/'ChatGPT/world_model/attestations/20261113_dq13_local.json';att=read(attp);assert att['passed'] and att['tests_run']==395 and att['skips']==[] and att['full_suite_rerun']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for f in read(D/'TEST_INPUTS_BEFORE.json')['files']:assert sha(R/f['path'])==f['sha256'],f['path']
ver=read(D/'verify_r2/out/VERIFY.json');assert ver['passed'];review=read(D/'SCIENTIFIC_REVIEW.json')
for f in review['files']:assert sha(R/f['path'])==f['sha256']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
auditp=D/'retention_r2/out/AUDIT.json';audit=read(auditp);assert audit['completed'] and audit['reclaimed_bytes']==0 and sha(R/audit['current_inventory_path'])==audit['current_inventory_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
 v=read(p);assert v['accounting']['active_processes']==0;assert not any(x.get('result')==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_death_valley_source_qualification'))
assert len(owners)==len(ctl['jobs'])==19 and sum(x['exit_code']!=0 for x in owners)==3 and ctl['unowned_failed_launch_seconds']==0
failed_requests=0
for name in ('preflight_r1','context_r1','quality_r1','acquire_r1','imagery_r1','image_native_r1'):
 failed_requests+=sum(x['status']=='FAILED' for x in read(D/name/'out/REPORT.json')['requests'])
failed_requests+=int(read(D/'image_screen_r1/out/REPORT.json')['overview']['status']=='FAILED');assert failed_requests==9
spent=sum(x['seconds'] for x in owners);assert spent<620;remaining=round(641.57-spent,2);stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
 v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256'];job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='DEATH_VALLEY_NATIVE_TERRAIN_VERIFIED_IMAGERY_QUALIFICATION_HELD'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=spent,owned_seconds_remaining=remaining,new_layouts=0,new_terrain_attempts=0,tests_passed=395,tests_skipped=0,retained_failed_owners=3,request_failures=9,source_admissions=0,retention_audit=auditp.relative_to(R).as_posix());save(D/'CONTROL.json',ctl)
next_work=('Recover dated imagery within the same Death Valley window before fan-sector/works/uncertainty qualification. '
 'Keep the unused approved layout for a meaningful completed source review. No additional elevation, roster approval or terrain attempt is indicated. '
 'A new bounded job must preserve the mandatory 300-second local-test reservation; no new allowance is requested or credited here.')
record=R/'ChatGPT/world_model/DEATH_VALLEY_SOURCE_QUALIFICATION_2026-11-13.md';base=record.read_bytes().split(b'\nWall-clock: pending')[0]
assert hashlib.sha256(base).hexdigest()==review['scientific_record_prefix_sha256']
pointer=('**13 November - Death Valley native terrain and partial source masks verified; imagery held.** '
 'Four native 30 m USGS tiles (212,693,983 bytes) now support all 1,000,000 study and 1,690,000 context cells on the 50 m grid. '
 'All 40 provenance features, 3,443 geology polygons and 10,358 quality/index features verify. Original DEM overlaps agree exactly; native-mosaic averaging removes the diagnosed partial-tile edge artifact. '
 'Known source-quality holds union to 11.4425 km2; mapped alluvial candidates are 479.9925 km2, with 133.375 km2 after provisional contact/quality screens, still unqualified. '
 'Sixty dated imagery records cover 2,061.9625 km2 nominally; twenty records remain unresolved and no image pixels verify after bounded service failures. '
 'Nineteen owners closed, including three retained failures; nine request failures remain. '
 f'395 fresh local tests pass, zero skips; 10,934 pre/post inputs match. {remaining:.2f} owned seconds remain. '
 'The 50 GB retention audit is completed, with no deletion/move and historical accounting preserved. '
 'No source admission, terrain or styled layout; the one approved review remains unclaimed. Layouts192/allowance153 retain historical40 overrun and one available; attempts15/15. '
 'Manifestv6 and full LP hold unchanged. No additional allowance requested. Record: ChatGPT/world_model/DEATH_VALLEY_SOURCE_QUALIFICATION_2026-11-13.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=19,retained_failed_owners=3,request_failures=9,wall_seconds_since_reservation=wall,owned_seconds_charged=spent,unowned_failed_launch_seconds=0,remaining_seconds=remaining,tests=395,skips=0,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),native_elevation_bytes=212693983,numeric_study_cells=1000000,numeric_context_cells=1690000,source_admissions=0,newly_qualified_banks=0,new_layouts=0,layouts_available=1,new_terrain_attempts=0,production_manifest_unchanged=True,full_lp_plate_held=True,retention_audit=auditp.relative_to(R).as_posix(),retention_audit_sha256=sha(auditp),reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
round_files=sum(p.is_file() for p in D.rglob('*'))+2;ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
 tail=(f'\n## Closed local validation and resources\n\nAll 19 owners are closed, including three retained failures. Nine provider-request failures remain recorded. The fresh complete local run passes **395 tests, zero skips**. '
  'The [attestation](attestations/20261113_dq13_local.json) binds all 10,934 pre/post source-scope identities. No hosted CI is used. '
  f'**{remaining:.2f} owned seconds and {capacity-charge:,} output bytes remain.** The approved layout is unused; no further allowance is requested. '
  f'The completed retention audit examined 51,175 inventoried paths, measuring 35,125,928,797 currently retained bytes in that scope and identifying 31,387,657 bytes of verified duplicate opportunities. These remain retained until reference-preserving consolidation is prepared. No files were deleted or moved. '
  f'The historical prospective creation total through this close is {int(ret["new_payload_bytes_since_audit"])+charge:,} bytes; it is preserved in the audit baseline before the next interval starts.\n\n'
  f'Wall-clock since reservation: {wall:.3f} seconds through this checkpoint.\nCompute and disk consumed: {spent:.9f} owned seconds; {charge:,} conservatively inventoried bytes; no pre-owner charge.\nFiles added: {round_files} retained round files plus work record and attestation; shared metadata edits are inventoried.\nProduct value: native terrain and source-quality masks are verified; missing imagery remains a qualification gate.\n')
 write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record));summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
 raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(v['bytes'] for v in entries)+len(raw)+size
 save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total,active_owners_uncharged=[]))
 actual=ip.stat().st_size
 if actual==size and total==charge:break
 size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<500000000 and charge<capacity
network=sum(p.stat().st_size for p in D.rglob('response.bin'));assert network<=360000000
j['owners'].extend(owners);j['new_owned_seconds']+=spent;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=spent;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+spent,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+spent,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-spent,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['death_valley_source_qualification_20261113']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=next_work);j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];historical=int(ret['new_payload_bytes_since_audit'])+charge;assert historical>=50000000000
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret.setdefault('completed_audits',[]).append(dict(audit=auditp.relative_to(R).as_posix(),sha256=sha(auditp),closed_utc=stamp,creation_bytes_through_closing_baseline=historical,previous_creation_bytes_since_audit=ret['new_payload_bytes_since_audit'],closing_round_bytes=charge,reclaimed_bytes=0,inventory=str(ip),inventory_sha256=sha(ip),current_retained_bytes_in_audited_scope=audit['current_retained_bytes_in_scanned_scope']))
ret.update(new_payload_bytes_since_audit=0,last_audit_utc=stamp,last_audit_record=str(auditp),current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=True));save(rp,ret)
print(json.dumps(summary,indent=2))
