"""Reconcile the bounded analytical path diagnosis using immutable receipts.

REUSE CHECK: il14/close_failure.py and close_round.py supply the established
ledger, inventory, carried-attestation and four-pointer closure pattern. This
round inventories only new analytical output; prior terrain is never loaded.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,runpy,shutil,subprocess
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.pdclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
def replace(rel,old,new):
    p=R/rel;raw=p.read_bytes();assert raw.count(old.encode())==1,rel
    write(p,raw.replace(old.encode(),new.encode()))
ctl=read(D/'CONTROL.json');assert 'closed_utc' not in ctl and not O.exists()
runpy.run_path(str(D/'check_test_scope.py'))
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)];assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']]
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1135 and cl['owned_seconds_remaining']==80.63 and cl['new_output_bytes_remaining']==622863118
assert j['candidate_attempts_used']==j['candidate_attempts_max']==20 and cl['comparison_layouts_remaining']==0
assert cl['comparison_layouts_used_cumulative']==197 and al['comparison_layouts_cumulative_ceiling']==157
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for job in ctl['jobs']:
    p=D/(job['id']+'_owner.result.json');v=read(p)
    assert v['accounting']['active_processes']==0 and sha(R/job['worker'])==job['sha256']
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],active_processes=0,
        peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_analytical_drainage_path_diagnosis'))
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
assert ctl['attempts_started']==ctl['render_jobs_started']==0
layouts=0
diagnosisp=D/'diagnosis_r1/out/REPORT.json';verifyp=D/'verify_r1/out/VERIFY.json'
diagnosis=read(diagnosisp) if diagnosisp.exists() else dict(passed=False)
verification=read(verifyp) if verifyp.exists() else dict(passed=False)
passed=diagnosis['passed'] is True and verification['passed'] is True
directp=D/'direct_r1/out/REPORT.json';directvp=D/'direct_verify_r1/out/VERIFY.json'
direct=read(directp);directv=read(directvp)
passed=passed and direct['passed'] is True and directv['passed'] is True
assert directv['report_sha256']==sha(directp) and directv['witness_sha256']==sha(D/'direct_r1/out/WITNESS.npz')
assert directv['pointwise_global_lower_bound_attained'] and directv['prior_selected_forest_excludes_feasible_optimum']
if passed:
    assert all(v['exit_code']==0 for v in owners)
    assert verification['report_sha256']==sha(diagnosisp) and verification['arrays_sha256']==sha(D/'diagnosis_r1/out/ARRAYS.npz')
    assert verification['cases_checked']==32 and verification['transforms_checked']==16 and verification['nulls_bit_exact']==16
    assert verification['all_raw_flood_levels_match_exhaustive_oracle'] and verification['all_geometry_steps_transformed_exactly']
owned=sum(v['seconds'] for v in owners);advisory=read(D/'ADVISORY_ACCOUNTING.json')['charged_shell_seconds']
total=owned+advisory+ctl['unowned_failed_launch_seconds'];assert total<=60
remaining=round(ctl['starting_owned_seconds']-total,2);stamp=datetime.now(timezone.utc).isoformat()
status='ANALYTICAL_PATH_DIAGNOSIS_VERIFIED_REAL_MORPHOLOGY_HELD' if passed else 'ANALYTICAL_PATH_DIAGNOSIS_INCOMPLETE'
priorp=R/'ChatGPT/world_model/attestations/20261114_ia14_local.json';att=read(priorp)
assert att['passed'] and att['tests_run']==421 and not att['skips']
for row in att['files']:assert sha(R/row['path'])==row['sha256'],row['path']
att.update(written_utc=stamp,full_suite_rerun=False,carried_forward_from=dict(path=priorp.relative_to(R).as_posix(),sha256=sha(priorp)),
    source_revision_verified_after_run=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip(),
    no_production_source_changes=True,all_10948_input_identities_and_file_set_match=True,
    new_terrain_attempts=0,new_layouts=layouts,analytical_path_diagnosis_passed=passed,production_checkpoint_complete=False,
    analytical_avoidable_forest_restriction_verified=directv['prior_selected_forest_excludes_feasible_optimum'],
    production_acceptance=False,scientific_acceptance=False,
    limits_of_claim=['421 local tests are carried under exact unchanged inputs and file set, not rerun.',
        'This separate pass verifies small analytical fixtures and mapped solutions; no real terrain is generated or reloaded.',
        'No production edit or checkpoint recovery. Analytical evidence does not accept real morphology, novelty, banks or the full LP plate.'])
paths=[]
for pattern in ('*_owner.result.json','diagnosis_r1/out/*.json','diagnosis_r1/out/*.txt','verify_r1/out/*.json','verify_r1/out/*.txt','direct_r1/out/*.json','direct_verify_r1/out/*.json'):
    paths.extend(D.glob(pattern))
att['run_evidence_files']=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size) for p in sorted(paths)]
att['run_owned_seconds']=owned;att['run_owners_closed']=len(owners)
attp=R/'ChatGPT/world_model/attestations/20261114_pd14_local.json';assert not attp.exists();save(attp,att)
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,advisory_seconds_charged=advisory,
    total_processing_seconds_charged=total,owned_seconds_remaining=remaining,retained_failed_owners=sum(v['exit_code']!=0 for v in owners),
    tests_passed=421,tests_skipped=0,full_suite_rerun=False,new_terrain_attempts=0,new_layouts=layouts,source_admissions=0)
save(D/'CONTROL.json',ctl)
content=read(D/'CLOSE_CONTENT.json');pointer=content['pointer'].replace('{remaining}',f'{remaining:.2f}')
record=R/'ChatGPT/world_model/DRAINAGE_PATH_DIAGNOSIS_2026-11-14.md';assert not record.exists()
base=content['record'].encode();write(record,base)
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
replace('README.md',content['readme_old'],content['readme_new'])
replace('ChatGPT/world_model/attestations/README.md',content['attestation_old'],content['attestation_new'])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=len(owners),retained_failed_owners=sum(v['exit_code']!=0 for v in owners),
    owned_seconds_charged=owned,advisory_seconds_charged=advisory,total_processing_seconds_charged=total,remaining_seconds=remaining,
    carried_tests_passed=421,skips=0,full_suite_rerun=False,local_attestation=attp.relative_to(R).as_posix(),local_attestation_sha256=sha(attp),
    new_terrain_attempts=0,new_layouts=layouts,unused_approved_layouts=0,source_admissions=0,newly_qualified_banks=0,
    full_lp_plate_held=True,production_manifest_unchanged=True,production_checkpoint_complete=False,analytical_path_diagnosis_passed=passed,
    avoidable_forest_restriction_proved_on_fixture=True,real_frame_causality_not_proved=True,
    reclaimed_bytes=0,next=content['next'])
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md'}|{R/x for x in docs}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources\n\nCharged {total:.9f} processing seconds ({owned:.9f} owned plus {advisory:.7f} reported runner preparation) and {charge:,} new retained bytes. '
        f'Remaining: {remaining:.2f} seconds and {capacity-charge:,} bytes. Attempts 20/20 unchanged; layouts 197/allowance 157 retain the historical 40 overrun; 0 available. '
        'No real terrain is loaded, copied or charged again. No new credit, deletion, move or source admission.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory did not stabilize')
write(sp,raw);assert 0<charge<10000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=ctl['unowned_failed_launch_seconds']
j['non_owner_advisory_seconds_charged']=j.get('non_owner_advisory_seconds_charged',0)+advisory
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=total;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+total,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+total,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-total,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['comparison_layouts_used_cumulative']+=layouts;cl['comparison_layouts_remaining']-=layouts
assert cl['comparison_layouts_used_cumulative']==197 and cl['comparison_layouts_remaining']==0
j['analytical_drainage_path_diagnosis_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),attestation=str(attp),next=content['next'])
j['qualification_round_20261110']['next']=content['next'];j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
