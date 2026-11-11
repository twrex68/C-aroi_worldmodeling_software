"""Close the eight-area qualification round using the established ledger protocol.
REUSE CHECK: close_native_source_session_20261110 supplies preserved snapshots,
atomic publication, both clocks and the self-sized retained-payload inventory.
"""
from pathlib import Path
import datetime, hashlib, json, os, shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';b=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.close-tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,obj):
 old=p.read_bytes() if p.exists() else b'';nl='\r\n' if b'\r\n' in old else '\n'
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+(json.dumps(obj,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=b/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j=read(lp);ret=read(rp)
assert len(j['owners'])==418 and j['status']=='POLAND_WCS_ZERO_ARTIFACT_CONFIRMED'
assert j['candidate_attempts_used']==7 and ret['new_payload_bytes_since_audit']==18100428173
test=read(root/'test-results/qualification-final-20261110.json');assert test['passed'] and test['tests_run']==285 and not test['skipped']
science=read(b/'qualification_masks_20261110/out/READBACK.json');proof=read(b/'qualification_verify_20261110/out/READBACK.json');assert proof['status']=='INDEPENDENT_MASK_READBACK_PASS'
names=['qualification_inventory_20261110','qualification_context_20261110','qualification_screen_20261110','qualification_masks_20261110','qualification_verify_20261110'];owners=[]
for name in names:
 p=ev/(name+'_owner.result.json');r=read(p);assert r['state']=='WORKER_EXITED' and r['accounting']['active_processes']==0 and all(Path(o['result'])!=p for o in j['owners'])
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
now=datetime.datetime.now(datetime.timezone.utc);stamp=now.isoformat();out=b/'qualification_session_close_20261110';out.mkdir()
docs=['CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md']
for i,p in enumerate([lp,rp]+[root/n for n in docs]):shutil.copy2(p,out/('before_close_%d_'%i+p.name))
used=sum(o['seconds'] for o in owners);j['owners'].extend(owners);j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp=j['production_focused_plan_20261106'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==23406.79 and cl['comparison_layouts_used_cumulative']==93
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=round(cl['owned_seconds_remaining']-used,2)
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
cl['comparison_layouts_used_cumulative']+=5;cl['comparison_layouts_remaining']-=5;cl['layout_note']+=' | 10 Nov qualification: one eight-area screening contact and four confirm plates; crops only inspect the same contact. Five charged, three remain.'
record=root/'ChatGPT/world_model/LP_E024_QUALIFICATION_ROUND_2026-11-10.md'
publish(record,record.read_bytes()+f'\nResource execution: five successful owned jobs, {used:.6f} s charged, peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes, all children closed. Final full local suite: 285 tests, zero skips, {test["seconds"]:.6f} s. Byte accounting and before-close snapshots: `evidence/LP_R04_20261025/qualification_session_close_20261110/RETENTION.json`. The replacement allowance\'s `close_20261109` block is the current resource pointer; older root counters are historical.\n'.encode())
files=set(out.rglob('*'))
for name in names:files.update((b/name).rglob('*'));files.update(ev.glob(name+'_owner.*'))
scratch=root/'v3_new_world/modeling/scripts/_scratch'
scriptnames=['make_lp_manifest_v3_20261110.py','qualification_inventory_20261110.py','qualification_context_20261110.py','qualification_bank_20261110.py','qualification_masks_20261110.py','verify_qualification_masks_20261110.py','close_qualification_session_20261110.py']
for version in [64,65,66]:scriptnames += [f'make_earth_source_inspection_v{version}.py',f'earth_source_inspection_20261031_v{version}.py',f'earth_source_inspection_v{version}_null_proof.json']
files.update(scratch/n for n in scriptnames);files.add(record);files.add(b/'qualification_masks_20261110.contract.json');files.add(root/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json')
for pattern in ['ta020-*-20261110.log','qualification-*-20261110*']:files.update((root/'test-results').glob(pattern))
prior=set()
for invpath in j['new_payload_inventories']:
 p=Path(invpath)
 if p.is_file():prior.update(str(Path(r['path']).resolve()) for r in read(p).get('files',[]))
files={p for p in files if p.is_file() and str(p.resolve()) not in prior};rows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)];payload=sum(r['bytes'] for r in rows)
ip=out/'RETENTION.json';inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=stamp,files=rows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(rows)+1,excluded='Existing document/ledger rewrites, previously charged paths, Git objects and unmeasured network buffers. Retained payload, not total creation or sampled I/O.')
for _ in range(12):
 save(ip,inv);size=ip.stat().st_size
 if size==inv['inventory_bytes']:break
 inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
assert ip.stat().st_size==inv['inventory_bytes'];charge=inv['new_payload_bytes'];j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='EIGHT_SOURCE_CONFIRM_PLATES_PENDING';j['written_utc']=stamp
j['qualification_round_20261110']=dict(authority='go; Codex runs it',owners=owners,owned_seconds=used,inventory=str(ip),tests=285,skips=0,terrain_attempts=0,layouts=5,proposed_area_km2=science['total_proposed_area_km2'],shortfall_km2=-science['area_margin_km2'],usgs_share=science['provider_share'],source_count=8,mask_payload_sha256=science['mask_sha256'],plate_hashes=science['plates'],newly_admitted_area_km2=0,author_confirmation=False,next='Author confirms the four plates; then address measured eligible-area deficit under standing authority. No composition, sampling or fit before confirmation.')
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes'] and cl['new_output_bytes_remaining']>=0;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=inv['new_file_count'],written_utc=stamp));save(rp,ret)
pointer=(f'**10 November - eight-area qualification complete to confirm plates, author review pending.** The author\'s "go" replaces the 9 November mask hold. Proposed dry-source area is 6,920.196875 km2, a shortfall of 853.803125 km2 against unit-1 before later selection losses; USGS supplies 92.72 percent. Eight candidates, four provider lineages; Africa/Asia gaps remain. Original heights, three anchor masks and accepted water exclusions are preserved. Record and four plates: ChatGPT/world_model/LP_E024_QUALIFICATION_ROUND_2026-11-10.md. No new area is admitted; no composition, sampling or fit before plate confirmation. Poland, Japan, NSW, France and England stay out. TA-020 is fixed: 7-15 count law, current manifest v3; all 285 local tests pass with zero skips. PR #17 already merged fec0c6033. Owners 423; remaining {cl["owned_seconds_remaining"]:.2f} s; attempts 7/14; layouts 98/101, three remain; output remaining {cl["new_output_bytes_remaining"]} bytes. Next: author confirms the four proposed masks, then address the measured eligible-area deficit within standing authority; no provider round was reopened here.')
for name in docs:
 p=root/name;publish(p,pointer.encode()+b'\n\n'+p.read_bytes())
start=datetime.datetime(2026,11,11,3,7,5,tzinfo=datetime.timezone.utc)
entry=f'\n## 10 November 2026: eight-source qualification and confirm plates\n\n{pointer}\n\nFive owners succeeded; {used:.6f} s charged and all children closed. One screening contact plus four confirm plates, zero terrain attempts and zero physical shaping steps. Independent saved-mask checks passed. Full local suite 285 tests, zero skips; earlier failing boundary/old-fixture test logs retained. Manifest v3 verifies all local identities and still reports production_ready false.\nWall-clock spent: {(now-start).total_seconds():.1f} s from recorded checkpoint {start.isoformat()} through {stamp}; earlier reading and subsequent Git/CI are excluded.\nCompute and disk consumed: peak job memory {max(o["peak_memory_bytes"] for o in owners)} bytes; {charge} retained new bytes; {free} free bytes; retention {ret["new_payload_bytes_since_audit"]} bytes since audit. No 50 GB audit threshold crossed.\nFiles added: {inv["new_file_count"]} inventoried retained files. No file-count cap, cleanup, installation, terrain-source acquisition or outside provider round. Two missing screening images and full-footprint US mapped-water evidence support the same eight sources.\nProduct value: exact proposed eligibility masks replace gross downloaded-square area with an independently checked capacity ceiling and expose a measured shortfall and provider concentration before composition. The count and geographical-disjointness checks do not substitute for author confirmation or future target no-copy checks.\n'
plan=root/'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md';raw=plan.read_bytes();assert raw.count(b'\r\n')==498;publish(plan,raw+entry.encode());assert plan.read_bytes().count(b'\r\n')==498
p=root/'CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md';raw=p.read_bytes().replace(b'section 17 is current',b'section 18 is current').replace(b'The native-source continuation is on `codex/native-source-check-20261110`; check its CI/merge state on GitHub.',b'Native-source PR #17 is merged. The eight-area qualification continuation is on `codex/lp-qualification-20261110`; check its CI/merge state on GitHub.');publish(p,raw+('\n## 18. Eight-area qualification checkpoint, 10 November\n\n'+pointer+'\n').encode())
p=root/'ChatGPT/world_model/LP_E024_GLOBAL_SOURCE_ROSTER_2026-11-09.md';publish(p,p.read_bytes()+('\n## 10 November qualification checkpoint\n\n'+pointer+'\n').encode())
p=root/'ChatGPT/terrain_progress_audit_20261110/REPORT.md';publish(p,p.read_bytes()+('\n### Qualification execution and TA-020 closure, 10 November\n\n'+pointer+'\n\nTA-020 code and boundaries are corrected with a failing-before/passing-after regression. Scientific admission remains pending on the four plates. This execution did not implement or launch the audit\'s separate typed preparation-stage task; the author explicitly prohibited composition, sampling and fit before confirmation. TA-021 remains unanswered.\n').encode())
print(json.dumps(dict(owners=len(j['owners']),owned_seconds=used,remaining_seconds=cl['owned_seconds_remaining'],new_bytes=charge,output_remaining=cl['new_output_bytes_remaining'],retention_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free,new_file_count=inv['new_file_count'],layouts_remaining=cl['comparison_layouts_remaining']),indent=2))
