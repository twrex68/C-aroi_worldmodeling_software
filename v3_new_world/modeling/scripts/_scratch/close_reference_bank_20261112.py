"""Close approval integration with immutable before-ledgers and exact receipts.
REUSE CHECK: existing owned-process ledger and fixed-point payload accounting.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
 temp=p.with_name(p.name+'.bank-close.tmp')
 with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(temp,p)
def save(p,obj):
 old=p.read_bytes() if p.exists() else b'';s=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
 if b'\r\n' in old:s=s.replace('\n','\r\n')
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==764 and cl['owned_seconds_remaining']==3427.39 and cl['new_output_bytes_remaining']==5372606663
assert cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==122
names=['reference_bank_integration_20261112','reference_bank_integration_r2_20261112','reference_bank_verify_20261112','reference_bank_focused_20261112','reference_bank_tests_20261112']
files=set();owners=[]
for i,name in enumerate(names):
 p=E/(name+'_owner.result.json');r=read(p)
 assert r['accounting']['active_processes']==0
 assert (r['state'],r['exit_code'])==(('WORKER_FAILURE',1) if i==0 else ('WORKER_EXITED',0))
 assert not any(x['result']==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
 st=read(E/(name+'_owner.start.json'));parent=Path(st['work']).parent;assert parent.is_relative_to(B)
 files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
assert read(E/(names[-1]+'_owner.start.json'))['limits']['wall_seconds']==300
tests=read(B/'bt12/out/TESTS.json');assert tests['passed'] and tests['tests_run']==321 and not tests['skipped']
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
assert read(B/'bf12/out/TESTS.json')['passed']
assert read(B/'bv12/out/REPORT.json')['passed']
report=read(B/'bi12r2/out/REPORT.json')
for r in report.values():
 if isinstance(r,dict) and 'path' in r:assert sha(R/r['path'])==r['sha256']
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v4.json')==report['manifest']['sha256']
assert sum(x['seconds'] for x in owners[:2])<90 and owners[2]['seconds']<60 and owners[3]['seconds']<30 and owners[4]['seconds']<300
owned=sum(x['seconds'] for x in owners);remaining=round(3427.39-owned,2)
stamp=datetime.now(timezone.utc).isoformat();O=B/'reference_bank_checkpoint_20261112';O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
record=R/'ChatGPT/world_model/REFERENCE_BANK_INTEGRATION_2026-11-12.md'
pointer=('**12 November - confirmed study windows integrated for district carvers.** Author: "Approved, continue." The exact Spanish/Southland windows, roles and holds are confirmed for reference-bank evidence integration. Manifest v4 binds them and preserves v3 terrain/runner/gate fields. Seven A1 examples pass the numerical size screen: 11,096.332500 km2, three continents, USGS 61.020578 percent. This is not completed qualification. The two Spanish examples share a parent setting; collapsing that pair as a sensitivity check leaves six examples and 10,000.246250 km2. Retained Uruguay context is the preferred eighth example/fourth continent, subject to gaps. All 23 banks retain material; none newly qualified. '
 f'All five owners closed, including the retained syntax failure; {remaining:.2f} owned seconds remain. Full local suite: 321 tests, zero skips; test cap 300 seconds. Layouts remain 122/122, zero available; attempts 7/14. '
 'Approval, exact evidence, provider totals and next qualification work: ChatGPT/world_model/REFERENCE_BANK_INTEGRATION_2026-11-12.md. No further approval of the same plates is needed. No new download, footprint, fitting or generation occurred; no additional resources requested.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
 publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();publish(record,base)
(O/'PR_BODY.md').write_text('Binds the author-confirmed Spanish and Southland study windows, terrain roles and quality holds into the existing reference-bank manifest. A1 now has seven size-screened regional examples totaling 11,096.332500 km2 across three continents, with USGS at 61.02 percent. Readiness reports that collection progress separately from qualification, which remains open. The shared Andalusian parent-region sensitivity and retained Uruguay gaps stay explicit.\n\nManifest v4 preserves v3 runner/stage pins, terrain evidence and open production gates. README and CI use the current inventory; no source heights, exclusion masks or terrain outputs change. No new downloads or layouts.\n\nValidation: independent source/mask cell counts and 23 hashes, Kansas physical nonoverlap through a separate integer-grid check, unchanged non-reference manifest fields, 27 focused tests and the complete 321-test local suite with zero skips under the approved 300-second cap. Five owners closed and charged, including the retained initial syntax failure.\n\nGenerated with Codex.\n',encoding='utf-8')
paths=docs+['README.md','ChatGPT/world_model/TESTING.md','ChatGPT/world_model/production_readiness.py','ChatGPT/world_model/tests/test_production_readiness.py','ChatGPT/world_model/profiles/lp_production_manifest_v4.json','.github/workflows/production-tests.yml']
files.update(R/x for x in paths);files.add(record)
for name in ['integrate_reference_bank_20261112','integrate_reference_bank_20261112_r2','verify_reference_bank_20261112','test_reference_bank_20261112','close_reference_bank_20261112']:files.add(S/(name+'.py'))
files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=5,owned_seconds=owned,total_charged_seconds=owned,remaining_seconds=remaining,
 local_test_wall_cap_seconds=300,test_owner_seconds=owners[-1]['seconds'],tests=321,skips=0,focused_tests=27,
 layouts_used=0,layouts_remaining=0,terrain_attempts_used=0,new_elevation_downloads=0,newly_qualified_examples=0,newly_qualified_banks=0,
 screened_examples=7,screened_area_km2=11096.3325,screened_continents=3,approval=report['approval'])
for _ in range(16):
 tail=f'\nWall-clock spent: five exact owned start/result receipts, including the failed worker; syntax checks, editing, review and Git/CI are separate.\nCompute and disk consumed: {owned:.6f} charged seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5372606663-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; zero layouts and zero terrain attempts.\nProduct value: approved windows bound to the reusable inventory, honest collection-versus-qualification reporting and independently verified diversity/area accounting.\n'
 publish(record,base+tail.encode());e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_bytes=charge,remaining_bytes=5372606663-charge);sr=(json.dumps(summary,indent=2)+'\n').encode()
 se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(x['bytes'] for x in entries)+len(sr)+size
 save(ip,dict(written_utc=stamp,kind='confirmed-reference-bank-integration',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
 actual=ip.stat().st_size
 if actual==size and total==charge:break
 size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<50000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['qualification_round_20261110']['next']='Qualify representative source/context and regional independence using retained evidence; Uruguay is preferred for A1 variety, then measured other-bank gaps. No duplicate plate approval or terrain generation.'
j['reference_bank_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),approval=report['approval'],manifest=report['manifest'],new_qualified_examples=0,terrain_execution=False)
j['status']='CONFIRMED_REFERENCE_WINDOWS_INTEGRATED_QUALIFICATION_OPEN';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
