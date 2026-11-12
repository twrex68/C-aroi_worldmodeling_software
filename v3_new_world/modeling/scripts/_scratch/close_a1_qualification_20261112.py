"""Close bounded qualification and preserve its failures, review gate and receipts.
REUSE CHECK: exact owner receipts and fixed-point retention accounting.
"""
from pathlib import Path
from datetime import datetime,timezone
from decimal import Decimal
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=Path(__file__).parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
 tmp=p.with_name(p.name+'.qualification-close.tmp')
 with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
 os.replace(tmp,p)
def save(p,j):
 old=p.read_bytes() if p.exists() else b'';s=json.dumps(j,indent=2,ensure_ascii=False)+'\n'
 if b'\r\n' in old:s=s.replace('\n','\r\n')
 publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==769 and cl['owned_seconds_remaining']==3286.49 and cl['new_output_bytes_remaining']==5370511252
assert cl['comparison_layouts_remaining']==0 and al['comparison_layouts_cumulative_ceiling']==122
names=['uruguay_reference_diagnostic_20261112','a1_context_qualification_20261112','a1_context_verify_20261112','a1_context_verify_r2_20261112','uruguay_missing_plan_20261112','uruguay_missing_support_20261112','uruguay_recovery_features_20261112','uruguay_recovery_imagery_20261112','uruguay_recovery_landcover_20261112','uruguay_recovery_qualification_20261112','uruguay_recovery_verify_20261112','uruguay_reference_plate_20261112','a1_qualification_tests_20261112']
files=set();owners=[]
for i,name in enumerate(names):
 p=E/(name+'_owner.result.json');r=read(p);assert r['accounting']['active_processes']==0
 assert (r['state'],r['exit_code'])==(('WORKER_FAILURE',1) if i==2 else ('WORKER_EXITED',0)),(name,r['state'])
 assert not any(x['result']==str(p) for x in j['owners'])
 owners.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes']))
 parent=Path(read(E/(name+'_owner.start.json'))['work']).parent;assert parent.is_relative_to(B)
 files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
tests=read(B/'aqt12/out/TESTS.json');assert tests['passed'] and tests['tests_run']==321 and not tests['skipped']
assert read(E/(names[-1]+'_owner.start.json'))['limits']['wall_seconds']==300
for x in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/x['path'])==x['sha256']
assert read(B/'aqv12r2/out/REPORT.json')['passed'] and read(B/'urv12/out/REPORT.json')['passed']
ur=read(B/'urq12/out/REPORT.json');plate=read(B/'urp12/out/REPORT.json');assert plate['layouts']==1 and plate['mask_confirmation_pending']
for p in plate['plates']:assert sha(R/p['path'])==p['sha256']
assert ur['candidate_km2']==1225.993125 and ur['previous_screen_newly_held_km2']==0
owned=sum(x['seconds'] for x in owners);charged=owned+3;assert charged<2130
remaining=round(3286.49-charged,2);stamp=datetime.now(timezone.utc).isoformat();O=B/'a1_qualification_checkpoint_20261112';O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
save(O/'PREOWNER_REFUSALS.json',dict(charged_seconds=3,events=[dict(chunk='c09e4f',reason='Existing av12 output refused; untouched',seconds=1),dict(chunk='59ee83',reason='Sandbox Python access denied before owner',seconds=1),dict(chunk='2a778a',reason='Fresh job parent absent before owner',seconds=1)]))
approval=dict(author_verbatim='Approve one layout',scope='One Uruguay reference review layout for missing-data recovery inside existing 50 km view',render_cap_seconds=60,render_cap_bytes=30000000,prior_layout_ceiling=122,new_layout_ceiling=123,mask_confirmation=False,plate=plate['plates'][0])
save(O/'LAYOUT_APPROVAL.json',approval)
basebank=read(B/'bi12r2/out/BANK_REPORT.json')
total=Decimal('11096.332500')+Decimal(str(ur['candidate_km2']))
providers={'USGS 3DEP':Decimal('6771.046250'),'IGN/CNIG':Decimal('2336.745625'),'Environment Southland / LINZ lineage':Decimal('1988.540625'),'IDE Uruguay':Decimal(str(ur['candidate_km2']))}
decisions=dict(status='CONTEXT_CHECKS_PASSED_URUGUAY_REVIEW_PENDING',author_instruction='Proceed with the remaining US and Spanish qualification checks, and qualify the retained Uruguay window as the eighth example and fourth continent.',
 context_passed=['nebraska_loess','kansas_west','georgia_plain','iowa_till'],spanish_independence_passed=['campina_cordoba','campina_guadalete'],shared_spanish_parent='andalusian_sedimentary_campinas',
 permitted_evidence_use='Descriptive relative landform organization with recorded source limits; held cells only as visible context.',not_released=['calibrated error weights','absolute-height fusion','erosion-rate calibration','terrain generation'],
 remaining_consumer_gate='Bind source uncertainty and permitted uses before calibrated influence. Natural neighboring roles stay distinct from district core.',
 uruguay=dict(candidate_km2=ur['candidate_km2'],author_review_status='pending',package=ur['package'],verification=ident(B/'urv12/out/REPORT.json'),plate=plate['plates'][0]),
 confirmed_size_screen=dict(examples=7,area_km2=11096.3325,continents=3),if_uruguay_confirmed=dict(examples=8,area_km2=float(total),continents=4,providers={k:dict(area_km2=float(v),percent=float(v/total*100)) for k,v in providers.items()},spanish_parent_collapsed=dict(examples=7,area_km2=11226.239375,continents=4)),
 context_measurements=ident(B/'aq12/out/REPORT.json'),context_verification=ident(B/'aqv12r2/out/REPORT.json'),full_bank_qualification=False,manifest_unchanged=ident(R/'ChatGPT/world_model/profiles/lp_production_manifest_v4.json'))
save(O/'QUALIFICATION_DECISIONS.json',decisions)
record=R/'ChatGPT/world_model/A1_REFERENCE_QUALIFICATION_2026-11-12.md'
pointer=('**12 November - US/Spanish context checks passed; Uruguay review ready.** The four US landscape/context checks pass and Cordoba/Guadalete count as distinct local regions with a shared Andalusian parent/provider. '
 'Bounded recovery inside the existing Uruguay view adds 1,074.834375 km2 numeric support; unchanged conservative exclusions leave a proposed 1,225.993125 km2 representative landscape. Original heights and previous holds are preserved. '
 'The author approved one layout; its exact-mask confirmation is pending. If confirmed, A1 has eight size-screened examples, 12,322.325625 km2, four continents, USGS 54.95 percent. Current confirmed screen stays seven examples and 11,096.332500 km2. '
 f'All 13 owners are closed, including the retained verifier failure; three pre-owner refusals are charged. {remaining:.2f} owned seconds remain. Full local suite: 321 tests, zero skips, under the 300-second cap. Layouts 123/123, zero remain; attempts 7/14. '
 'Exact evidence, source-use limits and review plate: ChatGPT/world_model/A1_REFERENCE_QUALIFICATION_2026-11-12.md. No additional resources requested. Consumer uncertainty binding and full bank qualification remain open; no calibrated weights, fitting or generation released.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
 p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()+('\n## Closed checkpoint\n\n'+pointer+'\n').encode();publish(record,base)
(O/'PR_BODY.md').write_text('Closes the four US landscape-context checks and the Spanish regional-independence check for A1 reference studies. Bounded Uruguay recovery inside the approved footprint now supports a 1,225.993125 km2 proposed landscape after unchanged quality rules. The one approved review plate is ready; exact-mask confirmation remains pending.\n\nOriginal heights and accepted masks are preserved. Native source checks, complete land-cover IDs, dated imagery, conservative worked-feature exclusions and recorded use limits support the proposal. If confirmed, A1 reaches eight size-screened regional examples, 12,322.325625 km2 and four continents. No calibrated weights, generation or full-bank acceptance is inferred.\n\nValidation: independent all-cell height/readback checks, 2,150,400 image pixels, 1,515 feature IDs, 2,317 Uruguay and 9,295 US/Spanish source neighborhoods; complete local suite 321 tests with zero skips. All 13 owners and three pre-owner refusals are charged; one layout used. Two native-tile failures, one image timeout and the rejected long feature query remain recorded.\n\nGenerated with Codex.\n',encoding='utf-8')
files.update(R/x for x in docs+['README.md']);files.add(record)
scripts=['uruguay_reference_diagnostic_20261112','qualify_a1_context_20261112','verify_a1_context_20261112','verify_a1_context_20261112_r2','plan_uruguay_missing_support_20261112','uruguay_recovery_features_20261112','uruguay_recovery_imagery_20261112','uruguay_recovery_landcover_20261112','qualify_uruguay_recovery_20261112','verify_uruguay_recovery_20261112','uruguay_reference_plate_20261112','close_a1_qualification_20261112']
files.update(S/(s+'.py') for s in scripts);files.update(O.rglob('*'));assert all(p.exists() for p in files)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=13,owned_seconds=owned,preowner_seconds=3,total_charged_seconds=charged,remaining_seconds=remaining,tests=321,skips=0,local_test_wall_cap_seconds=300,layouts_used=1,layouts_remaining=0,terrain_attempts_used=0,newly_qualified_examples=0,newly_qualified_banks=0,limited_context_checks_passed=6,uruguay_candidate_km2=ur['candidate_km2'],author_mask_confirmation_pending=True)
for _ in range(16):
 tail=f'\nWall-clock spent: 13 exact owned receipts and three conservatively charged pre-owner refusals; editing, visual review and Git/CI are separate.\nCompute and disk consumed: {charged:.6f} charged seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5370511252-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; one layout and zero terrain attempts.\nProduct value: six context/variety checks closed and a verified Uruguay proposal large enough for the eighth example/fourth continent, without weakening quality holds.\n'
 publish(record,base+tail.encode());e=next(x for x in entries if x['path']==str(record));e.update(bytes=record.stat().st_size,sha256=sha(record))
 summary.update(new_bytes=charge,remaining_bytes=5370511252-charge);sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());totalbytes=sum(x['bytes'] for x in entries)+len(sr)+size
 save(ip,dict(written_utc=stamp,kind='a1-source-qualification-and-uruguay-review',files=entries+[se],inventory_bytes=size,new_payload_bytes=totalbytes,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]));actual=ip.stat().st_size
 if actual==size and totalbytes==charge:break
 size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<530000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=3
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
al['comparison_layouts_cumulative_ceiling']+=1;cl['comparison_layouts_used_cumulative']+=1;j['new_layouts']+=1
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['qualification_round_20261110']['next']='Author confirmation of exact Uruguay reference mask, then source-consumer use/uncertainty binding and full-bank qualification before generation.'
j['a1_qualification_checkpoint_20261112']=dict(record=str(record),summary=str(sp),inventory=str(ip),layout_approval=ident(O/'LAYOUT_APPROVAL.json'),decisions=ident(O/'QUALIFICATION_DECISIONS.json'),terrain_execution=False)
j['status']=decisions['status'];fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
