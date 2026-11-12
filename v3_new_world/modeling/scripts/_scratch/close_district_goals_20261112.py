"""Close the author-directed generator-bank correction and bounded checks.
REUSE CHECK: close_a1_arrangement's owner receipts, immutable before-ledgers,
atomic accounting and fixed-point retention inventory; no terrain changes.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'
S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    temp=p.with_name(p.name+'.district-goals.tmp')
    with temp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(temp,p)
def save(p,obj):
    old=p.read_bytes() if p.exists() else b''; text=json.dumps(obj,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:text=text.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+text.encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp); fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==743 and cl['owned_seconds_remaining']==4108.46 and cl['new_output_bytes_remaining']==5565599802
names=['district_reference_reconcile_20261112','district_reference_tests_20261112']; owners=[]; files=set()
for name in names:
    p=E/(name+'_owner.result.json'); result=read(p)
    assert result['state']=='WORKER_EXITED' and result['accounting']['active_processes']==0
    assert not any(row['result']==str(p) for row in j['owners'])
    owners.append(dict(result=str(p),seconds=result['elapsed_seconds'],state=result['state'],active_processes=0,
        peak_memory_bytes=result['accounting']['reported_peak_job_memory_bytes']))
    start=read(E/(name+'_owner.start.json')); parent=Path(start['work']).parent
    assert parent.is_relative_to(B);files.update(parent.rglob('*'));files.update(E.glob(name+'_owner.*'))
tests=read(B/'dt12/out/TESTS.json'); focused=read(B/'dr12/out/FOCUSED_TESTS.json')
assert tests['passed'] and tests['tests_run']==318 and not tests['skipped']
assert focused['passed'] and focused['tests_run']==24 and not focused['skipped']
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
screen=read(B/'dr12/out/REPORT.json'); readiness=read(B/'dr12/out/READINESS.json')
assert screen['banks_certified_complete_to_new_rule']==0
assert 'district_reference_bank_requirements_unmet' in readiness['blockers']
assert not readiness['district_reference_bank_requirements']['generation_area_limited_by_reference_area']
owned=sum(row['seconds'] for row in owners); remaining=round(4108.46-owned,2)
integration_remaining=read(B/'a1_arrangement_checkpoint_20261112/CHECKPOINT.json')['staged_integration_seconds_remaining']-owned
assert integration_remaining>=0
O=B/'district_reference_checkpoint_20261112';O.mkdir();stamp=datetime.now(timezone.utc).isoformat()
for index,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{index}_{p.name}')
record=R/'ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md'
base=record.read_bytes()+('''
## Reconciled result

The [saved-record screen](evidence/LP_R04_20261025/dr12/out/STATUS.md) preserves all prior data and approvals. Four A1 masks individually meet the size band: Nebraska 1,486.683125, Kansas 2,059.811250, Georgia 1,240.646875 and Iowa 1,983.905000 km2. Together they provide 6,771.046250 km2, all North America. At least three additional size-eligible distinct regional examples and 3,228.953750 km2 remain before the count/area minimum, plus complexity/transition and continental review. Enlarging an existing small landscape may address its size deficit but does not add a distinct source. No fresh mask acceptance is inferred.

The other 22 banks retain 173 raw windows/fragments at the saved 11 November cutoff. Of these, 125 fall within the nominal 1,000-5,000 km2 numeric-coverage band, 25 are below it, five are larger and 18 lack comparable spacing metadata. These values include context and may include water/artifacts; they are not newly measured qualified support. No bank is certified complete under the new contract. The detailed source identities and original readback hashes are retained in REPORT.json alongside the screen.

The existing production-readiness report now exposes the new policy and refuses to credit missing representative-sample metadata. Bound qualification/context and continental-exception evidence is hash checked; scientific semantics remain explicitly unverified. No arbitrary JSON citation can qualify terrain or authorize generation. Focused boundary tests: 24 passed, zero skips. Complete required suite: 318 passed, zero skips. These tests establish metadata behavior, not an implemented district carver.

Audit prompt v3 follows this corrected generator goal; v1 and v2 remain historical. No new download, footprint move, mask, layout, terrain attempt, fitted result or generated terrain is claimed. The source-capacity deficit from the old fitting test is retained as engineering evidence and removed from the active generator-collection gate.
''').encode()
publish(record,base)
(O/'PR_BODY.md').write_text('The author clarified that Earth-terrain fitting tests are engineering evidence, while the current collection serves district carvers that generate new terrain without copy/paste mosaics. This replaces the inherited target-basin donor-area gate with 7-15 distinct regional examples per district/subdistrict, 1,000-5,000 km2 each, at least 10,000 km2 per bank and three continents where possible, with quality before count.\n\nUpdates README, operating instructions, machine policy and recurring audit prompt v3. Readiness now reports area/count/identity/continent and qualification/context-evidence gaps; missing legacy metadata cannot complete a bank, and evidence identities remain separate from scientific qualification. Historical fitting paths and approvals are preserved.\n\nSaved-record reconciliation: four A1 masks meet the size band, totaling 6,771.046250 km2, all North America. The other banks retain 173 raw examples; 125 have nominal numeric coverage in the size band. No bank is newly qualified, and no source acquisition, layout or terrain was run.\n\nValidation: 24 focused readiness tests and the full 318-test suite pass with zero skips; actual Clarabel import required. Both owned jobs closed and charged within existing allowance.\n\nGenerated with Codex.\n',encoding='utf-8')
changed=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md','README.md',
 'ChatGPT/world_model/LP_PRODUCTION_INTEGRATION_PLAN_2026-11-07.md','ChatGPT/world_model/TERRAIN_CATEGORY_SPLITS_2026-11-09.md',
 'ChatGPT/world_model/TERRAIN_REFERENCE_ASSEMBLY_BRIEF_2026-11-09.md','ChatGPT/world_model/TESTING.md',
 'ChatGPT/world_model/production_readiness.py','ChatGPT/world_model/tests/test_production_readiness.py',
 'ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json','consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md',
 'consulting - claude/proposed_prompts/CEAROI_RECURRING_TERRAIN_AUDIT_PROMPT_v3.md']
files.update(R/p for p in changed);files.add(record);files.update(S.glob('*district*goals*20261112.py'));files.add(S/'district_reference_reconcile_20261112.py');files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=len(owners),owned_seconds=owned,remaining_seconds=remaining,
 staged_integration_seconds_remaining=integration_remaining,tests=318,skips=0,focused_tests=24,
 raw_examples_other_22_banks=173,raw_size_candidates=125,A1_size_eligible_mask_examples=4,A1_size_eligible_mask_area_km2=6771.046250,
 banks_newly_qualified=0,layouts_used=0,layouts_remaining=4,terrain_attempts_used=0,
 generator_area_cap_from_fitting_test=False,audit_prompt_version=3)
for _ in range(16):
    tail=f'\nWall-clock spent: see the two owned start/result receipts; author discussion, editing and Git/CI are separate.\nCompute and disk consumed: {owned:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5565599802-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; zero layouts or terrain attempts.\nProduct value: corrected generator requirements, enforceable metadata checks and a bounded inventory of reusable material and actual qualification gaps.\n'
    publish(record,base+tail.encode());entry=next(row for row in entries if row['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=5565599802-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
    total=sum(row['bytes'] for row in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,kind='district-generator-goal-correction',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(row['bytes'] for row in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<60000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=owned;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+owned,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+owned,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-owned,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['qualification_round_20261110']['next']='Qualify representative district/subdistrict landscapes against 7-15 examples, 1000-5000 km2 each, 10000 km2 per bank and three continents where possible, then demonstrate new terrain from district carvers. The historical fitting-test source-capacity deficit does not gate generator collection.'
j['district_reference_goals_20261112']=dict(record=str(record),policy='ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json',summary=str(sp),inventory=str(ip),historical_fitting_evidence_preserved=True,new_source_admission=False)
j['status']='DISTRICT_GENERATOR_REFERENCE_GOALS_CORRECTED';fp['status']=j['status'];j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
