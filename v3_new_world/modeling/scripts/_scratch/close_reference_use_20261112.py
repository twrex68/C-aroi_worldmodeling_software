"""Reconcile the source-use round without claiming concurrent work as our own.
REUSE CHECK: prior reference-bank closure's receipts, immutable before-ledgers
and fixed-point inventory. Add concurrent-test disclosure and ledger CAS checks.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig')); sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
 t=p.with_name(p.name+'.source-use-close.tmp')
 with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(t,p)
def save(p,obj):
 old=p.read_bytes() if p.exists() else b'';s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
 if b'\r\n' in old:s=s.replace('\n','\r\n')
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before_hashes=[sha(lp),sha(rp)];j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
start_seconds,start_bytes=2279.25,5130671789
assert len(j['owners'])==785 and cl['owned_seconds_remaining']==start_seconds and cl['new_output_bytes_remaining']==start_bytes
assert cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==123
names=['reference_use_focused_20261112','reference_use_qualification_20261112','reference_use_verify_20261112','reference_use_tests_20261112','reference_use_tests_r2_20261112']
files=set();owners=[]
for i,name in enumerate(names):
 p=E/(name+'_owner.result.json');r=read(p)
 assert r['accounting']['active_processes']==0 and (r['state'],r['exit_code'])==(('WORKER_FAILURE',1) if i==3 else ('WORKER_EXITED',0))
 assert not any(x['result']==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
 parent=Path(read(E/(name+'_owner.start.json'))['work']).parent;assert parent.is_relative_to(B)
 files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
tests=read(B/'rut12r2/out/TESTS.json');assert tests['passed'] and tests['tests_run']==339 and not tests['skipped']
external=[]
for row in tests['test_sources']:
 p=R/'ChatGPT/world_model'/row['path']
 if row['path']=='tests/test_district_descriptors.py':
  external.append(dict(path=row['path'],tested_sha256=row['sha256'],current_sha256=sha(p),included_in_commit=False,current_external_revision_verified=False))
 else:assert sha(p)==row['sha256']
first=read(B/'rut12/out/TESTS.json');assert len(first['failures'])==1 and 'test_every_profile_file_is_classified' in first['failures'][0][0] and not first['errors']
report=read(B/'ruq12/out/REPORT.json');qualified=read(B/'ruq12/out/QUALIFICATION.json');verified=read(B/'ruv12/out/REPORT.json')
assert verified['passed'] and verified['qualification_sha256']==sha(B/'ruq12/out/QUALIFICATION.json')
assert verified['verified_distributions']==240 and verified['verified_frames']==9
for key in ('manifest','qualification','approval'):assert sha(R/report[key]['path'])==report[key]['sha256']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==report['manifest']['sha256']
assert qualified['consumer_code']==ident(R/'ChatGPT/world_model/reference_use.py')
owned=sum(x['seconds'] for x in owners);assert owned<720
remaining=round(start_seconds-owned,2);stamp=datetime.now(timezone.utc).isoformat();O=B/'reference_use_checkpoint_20261112';O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
save(O/'CONCURRENT_TEST_DISCLOSURE.json',dict(external_test_snapshots=external,local_run_tests=339,tracked_branch_tests=330,
 note='Nine external tests passed as loaded during this run; their file subsequently changed. This result does not validate that changed revision. External code/evidence stays outside this commit and this round resource accounting.',
 pending_external_owners='ChatGPT/world_model/evidence/LP_R04_20261025/cdc12',pending_external_spend_reconciled=False))
record=R/'ChatGPT/world_model/SOURCE_USE_QUALIFICATION_2026-11-12.md'
pointer=('**12 November - source-use qualification completed for relative landform comparison.** Author proceeds and grants standing content acceptance to sources/plates meeting the articulated qualifications; no repeat approval is needed for compliant content. Manifest v6 binds eight A1 landscapes, 12,322.325625 km2, four continents, USGS 54.95 percent. Complete eligible 50 m comparison support is 12,071.28 km2; every example remains above 1,000 km2. '
 'The executable consumer enforces complete eligible stencils and separate roles, with uncertain boundaries excluded from role-specific summaries. Absolute error remains unknown; absolute-height fusion, invented weights, erosion-rate calibration and Earth-patch seeding are refused. Independent verification checks nine frames, 240 distributions and 33 hashes. '
 f'All five round owners are closed, including the retained profile-index test failure; {remaining:.2f} ledger seconds remain, before pending concurrent descriptor-work spend. Full local run: 339 tests, zero skips, including nine separately developed tests at their loaded snapshot; this branch contains 330 tests. '
 'Layouts remain 123/123, zero available; attempts 7/14. Record: ChatGPT/world_model/SOURCE_USE_QUALIFICATION_2026-11-12.md. Concurrent descriptor work exposes mixed-role and complete-window measurement limitations; repair/integrate that existing work before the opt-in carver test. No source masks, terrain pins or production gates changed; no new download, layout or terrain attempt.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();publish(record,base)
(O/'PR_BODY.md').write_text('Closes A1 source-use qualification for relative landform comparison. Eight accepted landscapes retain 12,322.325625 km2 across four continents; exact complete-cell reduction leaves 12,071.28 km2 of eligible 50 m comparison support, with every example above 1,000 km2. Manifest v6 binds the permitted use, source lineage/licences, unknown absolute errors and existing masks.\n\nThe consumer excludes held observations from every measurement stencil, separates reviewed roles and uncertain boundaries, and exports summaries rather than Earth patches. It refuses absolute-height fusion, invented error weights and erosion-rate calibration. Source masks, terrain pins and production gates remain unchanged. Full carver descriptors and generated-terrain fidelity still require their own evidence; concurrent untracked carver work is preserved outside this PR.\n\nValidation: independent all-source readback, nine frames, 240 distributions and 33 hashes. Eight added regressions cover analytical planes, datum shifts, excluded-cell poison, gaps, role uncertainty and forbidden uses. Complete local suite: 339 passed, zero skips, including nine concurrent tests at their loaded snapshot; the tracked branch contains 330 tests. The initial suite failure exposed a missing profile-index entry, now fixed and retained as evidence. Five owned jobs are charged; no downloads, layouts or terrain attempts.\n\nGenerated with Codex.\n',encoding='utf-8')
paths=docs+['README.md','.github/workflows/production-tests.yml','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/production_readiness.py','ChatGPT/world_model/reference_use.py',
 'ChatGPT/world_model/tests/test_production_readiness.py','ChatGPT/world_model/tests/test_reference_use.py','ChatGPT/world_model/profiles/INDEX.json','ChatGPT/world_model/profiles/INDEX.md',
 'ChatGPT/world_model/profiles/reference_use_a1_v1.json','ChatGPT/world_model/profiles/lp_production_manifest_v6.json','ChatGPT/world_model/tools/qualify_reference_use.py','ChatGPT/world_model/tools/verify_reference_use.py']
files.update(R/p for p in paths);files.add(record);files.add(Path(__file__).resolve());files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=5,owned_seconds=owned,total_charged_seconds=owned,remaining_seconds=remaining,
 local_tests=339,tracked_branch_tests=330,skips=0,focused_tests=6,local_test_wall_cap_seconds=300,
 layouts_used=0,layouts_remaining=0,terrain_attempts_used=0,new_downloads=0,comparison_qualified_sources=8,
 source_area_km2=12322.325625,complete_50m_comparison_area_km2=12071.28,continents=4,
 qualification_scope='relative_landform_comparison',full_terrain_production_qualified=False,
 approval=report['approval'],manifest=report['manifest'],qualification=report['qualification'],verification=ident(B/'ruv12/out/REPORT.json'),
 concurrent_work_accounted=False,concurrent_disclosure=ident(O/'CONCURRENT_TEST_DISCLOSURE.json'))
for _ in range(16):
 tail=f'\nWall-clock spent: five exact owned receipts, including the diagnosed failed suite; editing and Git/CI are separate.\nCompute and disk consumed: {owned:.6f} charged seconds; {charge:,} new bytes. Central balance: {remaining:.2f} seconds and {start_bytes-charge:,} bytes, before pending concurrent descriptor-work accounting.\nFiles added/accounted: {len(entries)+2} paths or versions; zero layouts and zero terrain attempts.\nProduct value: eight sources now have enforceable permitted uses, preserved uncertainty and independently verified 50 m comparison support for the next carver step.\n'
 publish(record,base+tail.encode());e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_bytes=charge,remaining_bytes=start_bytes-charge);sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(x['bytes'] for x in entries)+len(sr)+size
 save(ip,dict(written_utc=stamp,kind='source-use-qualification',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[],pending_concurrent_work='cdc12, separate integrating chat'));actual=ip.stat().st_size
 if actual==size and total==charge:break
 size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<100000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['qualification_round_20261110']['next']='Integrate the existing carver descriptor study with source-use policies, separate roles and mask-complete support; then bounded new-terrain test in the installed producer. No repeat approval of compliant sources/plates; preserve resource limits and unresolved exceptions.'
j['reference_use_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),approval=report['approval'],manifest=report['manifest'],qualification=report['qualification'],pending_concurrent_work='cdc12 not reconciled here')
j['status']='EIGHT_SOURCES_QUALIFIED_FOR_RELATIVE_COMPARISON_CARVER_VALIDATION_OPEN';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes']
assert [sha(lp),sha(rp)]==before_hashes,'Concurrent ledger change; do not overwrite'
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
