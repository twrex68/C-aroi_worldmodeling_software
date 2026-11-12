"""Administrative close, reusing atomic publication and fixed-point byte inventory.

Freeze complete prose before hashing. Charge failed transfers and both test
timeouts. This closes evidence only; admission and publication remain held.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil, time
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'; S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.spanish-close.tmp')
 with tmp.open('xb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
 for attempt in range(8):
  try: os.replace(tmp,p); return
  except PermissionError:
   if attempt==7: raise
   time.sleep(.15)
def save(p,j): publish(p,(json.dumps(j,indent=2,ensure_ascii=False)+'\n').encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp); fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==671 and cl['owned_seconds_remaining']==506.1 and cl['new_output_bytes_remaining']==310680195
assert cl['comparison_layouts_remaining']==3 and al['comparison_layouts_cumulative_ceiling']==112
names=['spain_review_'+n+'_20261111' for n in ('context','jpeg','features','context_finish','screen','masks','masks_r2','verify','plates','tests','tests_r2')]
owners=[]
for name in names:
 p=E/(name+'_owner.result.json'); v=read(p)
 assert v['accounting']['active_processes']==0 and not any(x['result']==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
used=sum(v['seconds'] for v in owners); remaining=round(506.1-used,2); assert remaining>0
assert owners[-1]['state']==owners[-2]['state']=='TIME_LIMIT'
assert not (B/'spain_review_tests_r2_20261111/out/TESTS.json').exists()
proposal=read(B/'spain_review_masks_r2_20261111/out/REPORT.json'); proof=read(B/'spain_review_verify_20261111/out/REPORT.json')
plates=read(B/'spain_review_plates_20261111/out/REPORT.json'); assert proof['passed'] and proposal['proposed_addition_km2']==304.438125
for p in plates['plates']: assert sha(R/p['path'])==p['sha256'] and sha(R/p['masks'])==p['masks_sha256']
assert j['current_qualified_A1_bank']['admitted_area_km2']==7254.796875
O=B/'spain_review_checkpoint_20261111'; O.mkdir(); stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names); wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md',
 'ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md',
 'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]): shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - Spanish review plates prepared; confirmation and local suite pending.** The author approved three layouts, all completed: '
 'one screening contact and two exact exclusion plates. Proposed additions: Cordoba 117.905000 km2, Guadalete 186.533125 km2, total 304.438125 km2. '
 'Current A1 admission remains 7,254.796875 km2, deficit 519.203125 km2, USGS 88.44 percent. If both masks are confirmed: 7,559.235000 km2, '
 'deficit 214.765000 km2 before selection losses, USGS 84.88 percent. Eight distinct examples remain eight. All 18 dated aerial tiles were inspected; '
 'first-coverage LiDAR product lineage is retained; SIOSE failed and road catalogues are partial. Conservative exclusions and separate saved-mask/raw-image checks pass. '
 f'All 11 owners are closed; {remaining:.2f} owned seconds remain. Layouts 112/112, zero remain; attempts 7/14. '
 'Both local suite attempts timed out (80 s and 60 s); the second logs 274 completed OK cases, not a passing suite. '
 'The prior 309-test pass is historical. Publication awaits complete required tests and additional compute allowance. '
 'Exact plates, masks, limitations and decision list: ChatGPT/world_model/SPANISH_SOURCE_REVIEW_2026-11-11.md. '
 'No new source admission, composition, fitting, applied DSM weights, footprint move or stereo production.')
for rel in docs:
 p=R/rel; raw=p.read_bytes(); bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''; nl='\r\n' if b'\r\n' in raw else '\n'
 assert b'Spanish review plates prepared; confirmation and local suite pending' not in raw
 extra=''
 if rel.endswith('LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'):
  extra='\n\n**Review lesson:** Prefer bounded JPEG aerial screening when PNG transfers repeatedly time out. Retain pagination and failed land-cover evidence; partial features support exclusions, not absence claims. Keep test progress visible: a timed-out buffered suite has no passing result. Reserve a larger full-suite margin before costly source requests.'
 publish(p,bom+(pointer+extra+'\n\n').replace('\n',nl).encode()+raw[len(bom):])
p=R/'README.md'; text=p.read_text(encoding='utf-8-sig'); old=next(x for x in text.splitlines() if x.startswith('Current source-support checkpoint:'))
new=('Current source-support checkpoint: [three Spanish review layouts are prepared](ChatGPT/world_model/SPANISH_SOURCE_REVIEW_2026-11-11.md). '
 'A1 still admits 7,254.796875 km2 across eight examples, short by 519.203125 km2 before selection losses, with USGS supplying 88.44 percent. '
 'Two proposed Spanish additions total 304.438125 km2 and await exact-mask confirmation; if confirmed, 214.765000 km2 would still be missing. '
 'Independent mask checks pass, but both new local full-suite attempts timed out; publication remains pending. This is source-bank preparation for the generated 50 m Lishan/Palantine plate.')
publish(p,text.replace(old,new).encode())
record=R/'ChatGPT/world_model/SPANISH_SOURCE_REVIEW_2026-11-11.md'
extra=('\n\n## Validation and continuation boundary\n\n'
 'The source/mask verifier passed. The required unchanged v5 full suite did not complete under its 80-second owner cap. Its buffered test runner published no TESTS.json, so no test count or pass is inferred. '
 'One retry used a flushed progress tee, without timed stack dumping and without changing test selection, assertions or required Clarabel import. It also reached its 60-second cap. '
 'Its preserved log shows 274 completed OK cases, zero logged ERROR/FAIL cases, and the next supervisor child-failure test started without a completion line. That identifies the last observed test, not the cause of slowness or a test failure. '
 'Both owners have zero active processes. Their complete elapsed times are charged. The earlier 309-test pass remains historical and is not substituted for a current completed run. '
 'No passing local suite, push, PR, CI result or merge is claimed at this checkpoint.\n\n'
 'The two decisions needed to continue are: (1) confirm both exact Spanish masks/plates or specify changes; (2) approve 240 additional owned seconds for completing the required suite and diagnosing any repeat timeout, then publishing the checked work. '
 'This requests no further layouts, data downloads, source admission beyond a separate mask confirmation, composition or fitting. '
 'The numerical allowance is recorded in the current ledger and AGENTS.md. TESTING.md requires the complete suite before integration/push. Existing output allowance is sufficient for bounded test reports.\n')
body=record.read_bytes()+extra.encode(); publish(record,body)
review=dict(status='AWAITING_AUTHOR_CONFIRMATION_AND_COMPLETE_LOCAL_SUITE',plates=plates['plates'],screening_contact=read(B/'spain_review_screen_20261111/out/REPORT.json')['plate'],
 proposed_addition_km2=304.438125,current_admitted_km2=7254.796875,hypothetical_admitted_km2=7559.235,hypothetical_shortfall_km2=214.765,
 current_provider_areas_km2=proof['current_provider_areas_km2'],hypothetical_provider_areas_km2=proof['hypothetical_provider_areas_km2'],
 proposed_sources=proposal['results'],newly_admitted_km2=0,source_count=8,layouts_charged=3,tests_passed=False,proposed_additional_owned_seconds=240)
save(O/'REVIEW.json',review)
summary=dict(written_utc=stamp,owners_charged=11,owned_seconds=used,remaining_seconds=remaining,layouts_used=3,layouts_remaining=0,terrain_attempts_used=0,
 source_verifier_passed=True,local_suite_completed=False,local_suite_timeouts=2,retry_completed_ok_cases=274,admitted_area_km2=7254.796875,
 newly_admitted_km2=0,proposed_addition_km2=304.438125,hypothetical_shortfall_km2=214.765,publication_pending=True)
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names: files.update((B/name).rglob('*')); files.update(E.glob(name+'_owner.*'))
files.update((B/'spain_review_approval_20261111').rglob('*')); files.update(O.rglob('*'))
files.update(S.glob('spain_review_*20261111.py')); files.add(S/'approve_spain_review_20261111.py')
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json'; sp=O/'CHECKPOINT.json'; size=charge=0
for _ in range(16):
 tail=(f'\nWall-clock spent: {wall:.2f} seconds from first owner to evidence close; later administrative Git work excluded.\n'
  f'Compute and disk consumed: {used:.6f} owned seconds; {charge:,} retained bytes. Remaining: {remaining:.2f} seconds and {310680195-charge:,} bytes.\n'
  f'Files added/accounted: {len(entries)+2} paths or versions; three layouts charged, zero remain. File counts are audit information.\n'
  'Product value: three review layouts and exact verified Spanish exclusions, with a 214.765000 km2 hypothetical deficit and explicit confirmation/test decisions toward the 50 m Lishan/Palantine plate.\n')
 publish(record,body+tail.encode()); e=next(e for e in entries if e['path']==str(record)); e.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_bytes=charge,remaining_bytes=310680195-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
 sr=(json.dumps(summary,indent=2)+'\n').encode(); se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
 total=sum(e['bytes'] for e in entries)+len(sr)+size
 inventory=dict(written_utc=stamp,kind='spanish-source-review',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,
  inventoried_path_count=len(entries)+2,active_owners_uncharged=[],note='All complete/partial imagery, feature failures, masks, plates, timeout progress, scripts, final prose and pre-close snapshots charged. Accepted sources are read only.')
 save(ip,inventory); actual=ip.stat().st_size
 if actual==size and total==charge: break
 size=actual; charge=sum(e['bytes'] for e in entries)+len(sr)+actual
else: raise AssertionError('Inventory did not stabilize')
publish(sp,sr); assert 0<charge<310680195
j['owners'].extend(owners); j['new_owned_seconds']+=used; j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']; fp['charged_seconds_this_cycle']+=used; fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2); cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2); al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
cl['comparison_layouts_used_cumulative']+=3; cl['comparison_layouts_remaining']=0
cl['layout_note']+=' | 11 Nov Spain: one screening contact and two final confirmation plates, all three charged; zero remain.'
j['new_cycle_payload_bytes']+=charge; j['new_payload_inventories'].append(str(ip)); cl['new_output_bytes_this_cycle']+=charge; cl['new_output_bytes_remaining']-=charge; al['new_output_bytes_remaining_at_record']-=charge
j['status']='SPANISH_REVIEW_HELD_FOR_CONFIRMATION_AND_LOCAL_TESTS'; j['written_utc']=stamp
j['spain_review_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),review=str(O/'REVIEW.json'),owners=owners)
j['qualification_round_20261110']['next']='Confirm exact Spanish masks; approve 240 owned seconds for complete tests and publication. No composition/fitting. See SPANISH_SOURCE_REVIEW_2026-11-11.md.'
free=shutil.disk_usage(R).free; assert free>=j['min_free_bytes']; save(lp,j)
ret['new_payload_bytes_since_audit']+=charge; ret['current_free_disk_bytes']=free; ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp)); save(rp,ret)
print(json.dumps(summary,indent=2))
