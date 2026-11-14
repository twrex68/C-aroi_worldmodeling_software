"""Close the bounded repair/preflight pass using the existing sv14 ledger protocol.

REUSE CHECK: sv14/close_round.py supplies owner reconciliation, immutable
inventory and fixed-point byte accounting. This pass has partial tests and
one retained wrapper failure; no terrain/layout/resource credit is inferred.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'checkpoint'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,raw):
    tmp=p.with_name(p.name+'.fmclose.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    write(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw)
ctl=read(D/'CONTROL.json')
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
before=[sha(lp),sha(rp)]
assert before==[ctl['ledger_before_sha256'],ctl['retention_before_sha256']] and not O.exists()
j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==1098 and cl['owned_seconds_remaining']==54.46 and cl['new_output_bytes_remaining']==3049831647
assert cl['comparison_layouts_used_cumulative']==195 and cl['comparison_layouts_remaining']==0
assert j['candidate_attempts_used']==j['candidate_attempts_max']==17 and cl['terrain_attempts_remaining']==0
assert al['comparison_layouts_cumulative_ceiling']==155 and ret['new_payload_bytes_since_audit']==197500610
attp=R/'ChatGPT/world_model/attestations/20261114_fm14_partial.json';att=read(attp)
assert not att['passed'] and att['focused_passed'] and att['focused_tests']==3 and att['full_suite_pending']
for f in att['files']:assert sha(R/f['path'])==f['sha256'],f['path']
for rel,digest in att['source_hashes'].items():assert sha(R/rel)==digest,rel
assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
owners=[]
for p in sorted(D.glob('*_owner.result.json')):
    v=read(p);assert v['accounting']['active_processes']==0
    assert v['exit_code']==(1 if p.name=='focused_r1_owner.result.json' else 0)
    assert not any(x.get('result')==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],exit_code=v['exit_code'],
        active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes'],source='codex_plate_scale_marine_preflight'))
assert len(owners)==len(ctl['jobs'])==5 and ctl['unowned_failed_launch_seconds']==0
assert ctl['terrain_attempts_authorized']==ctl['layouts_authorized']==0
owned=sum(v['seconds'] for v in owners);assert owned<ctl['reservation_owned_seconds']
remaining=round(ctl['starting_owned_seconds']-owned,2);assert remaining>=0
stamp=datetime.now(timezone.utc).isoformat();wall=(datetime.fromisoformat(stamp)-datetime.fromisoformat(ctl['written_utc'])).total_seconds()
for job in ctl['jobs']:
    v=read(D/(job['id']+'_owner.result.json'));assert sha(R/job['worker'])==job['sha256']
    job.update(status=v['state'],elapsed_seconds=v['elapsed_seconds'])
status='HELPER_REPAIRED_FOCUSED_TESTS_SCALE_AND_MARINE_PASS_FULL_SUITE_PENDING'
ctl.update(status=status,closed_utc=stamp,owned_seconds_charged=owned,total_processing_seconds_charged=owned,
    owned_seconds_remaining=remaining,retained_failed_owners=1,focused_tests_passed=3,focused_skips=0,
    full_suite_rerun=False,full_suite_pending=True,publication_held=True,new_layouts=0,new_terrain_attempts=0,source_admissions=0)
save(D/'CONTROL.json',ctl)
next_work='Author decision on the exact +1500-second, one-attempt/one-layout full-frame v2 proposal, using 3GB existing storage. Scope release and fresh full tests precede one candidate. Eleven banks and final-shore/marine/full LP gates remain.'
record=R/'ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md';base=record.read_bytes().split(b'\nWall-clock: pending')[0]
pointer=('**14 November - helper custody repaired; full-frame analytical drainage and marine controls verify.** '
    'Explicit v141 identity and fresh/resume mutation refusal pass three focused tests. The omission is reproduced; one diagnostic wrapper misclassified the expected assertion and is retained/charged. '
    'The complete suite is pending, so publication stays held; the previous413-test pass does not cover the two changed source files. '
    'One temporary analytical flood checks all11,864,181 cells and11,861,342 edges, taking3.141455 kernel seconds with4,981,506,048-byte owner peak including touched caller reserve. This is not whole-producer performance. '
    'Complete Libera/Kunis retained masks verify; Palan receiving identity stays separate. P1f requires final shoreline before GIS sea polygons, correcting later drafting shorthand. '
    f'Five owners close, one retained failure; {remaining:.2f} owned seconds remain. '
    'Attempts17/17; layouts195/allowance155 preserve historical40 overrun, none available. No new terrain, layout, download, source admission or credit. '
    'A frozen1500-second full-frame proposal requests+1500 seconds, one attempt and one layout with3GB existing storage and the exact v2 scope amendment; pending/uncredited. '
    'Accepted rr14 component, manifestv6, eleven-bank requirement and full LP hold remain. '
    'Record: ChatGPT/world_model/PLATE_SCALE_AND_MARINE_PREFLIGHT_2026-11-14.md.')
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+pointer.encode()+nl*2+raw[len(bom):])
O.mkdir()
for i,p in enumerate((lp,rp)):shutil.copy2(p,O/f'before_{i}_{p.name}')
summary=dict(written_utc=stamp,owners_reconciled=5,retained_failed_owners=1,administrative_failed_launches=0,
    wall_seconds_since_reservation=wall,owned_seconds_charged=owned,total_processing_seconds_charged=owned,
    remaining_seconds=remaining,focused_tests_passed=3,focused_skips=0,full_suite_pending=True,publication_held=True,
    partial_test_record=attp.relative_to(R).as_posix(),partial_test_record_sha256=sha(attp),
    new_layouts=0,new_terrain_attempts=0,source_admissions=0,newly_qualified_banks=0,full_lp_plate_held=True,
    production_manifest_unchanged=True,prior_rr14_acceptance_preserved=True,prior_retention_audit_preserved=True,
    reclaimed_bytes=0,next=next_work)
paths={p for p in D.rglob('*') if p.is_file()}|{record,attp,R/'README.md',R/'ChatGPT/world_model/attestations/README.md',R/'ChatGPT/world_model/TESTING.md'}|{R/x for x in docs}|{R/x for x in att['source_hashes'] if x.startswith('ChatGPT/')}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
ip,sp=O/'RETENTION.json',O/'CHECKPOINT.json';charge=size=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    tail=(f'\n## Closed resources and publication\n\nFive owners closed, including the retained wrapper failure. Charged **{owned:.9f} seconds** and **{charge:,} inventoried bytes**. '
        f'Remaining: **{remaining:.2f} seconds and {capacity-charge:,} output bytes**. No new terrain/layout allowance, credit or source admission. '
        'The complete local suite is pending; no commit, push or PR is claimed for this changed work. '
        'The +1500-second/one-attempt/one-layout request is pending and uncredited.\n\n'
        f'Wall-clock since reservation: {wall:.3f} seconds. Files inventoried: {len(entries)+2}. '
        'No deletion or move. Product value: repaired dependency custody, measured full-frame drainage allocation, verified marine controls and a concrete next terrain test.\n')
    write(record,base+tail.encode());row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(written_utc=stamp,files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],
        inventory_bytes=size,new_payload_bytes=payload,active_owners_uncharged=[]))
    actual=ip.stat().st_size
    if actual==size and payload==charge:break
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
cl['layout_note']+=' | fm14: no new layout or attempt; full-frame analytical and marine-control checks only. Accepted rr14 judgment and historical40 overrun unchanged.'
j['plate_scale_marine_20261114']=dict(record=str(record),checkpoint=str(sp),inventory=str(ip),partial_test_record=str(attp),
    pending_request=str(D/'proposal_r1/out/NEXT_ROUND_PLAN.json'),next=next_work)
j['qualification_round_20261110']['next']=next_work;j['status']=fp['status']=status;j['written_utc']=stamp
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'] and [sha(lp),sha(rp)]==before
save(lp,j);ret['new_payload_bytes_since_audit']+=charge;ret.update(current_free_disk_bytes=free,written_utc=stamp)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,
    written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
