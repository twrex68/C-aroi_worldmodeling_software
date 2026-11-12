"""Close confirmation/source checks using the established atomic ledger recipe.

REUSE CHECK: close_uruguay_final_20261111 and its documentation reconciliation
already define owner accounting and byte inventories. This administrative
successor freezes all final prose before hashing, keeps historical approvals,
and adds one current composite bank pointer. No scientific worker imports it.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import time

R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'
B=E/'LP_R04_20261025'; S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p, raw):
    tmp=p.with_name(p.name+'.confirmation-close.tmp')
    with tmp.open('xb') as f:
        f.write(raw); f.flush(); os.fsync(f.fileno())
    for attempt in range(8):
        try:
            os.replace(tmp,p); return
        except PermissionError:
            if attempt==7: raise
            time.sleep(.15)
def save(p,j):
    raw=p.read_bytes() if p.exists() else b''
    nl='\r\n' if b'\r\n' in raw else '\n'
    publish(p,(json.dumps(j,indent=2,ensure_ascii=False)+'\n').replace('\n',nl).encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp); fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==663 and cl['owned_seconds_remaining']==625.8
assert cl['new_output_bytes_remaining']==323159006 and cl['comparison_layouts_remaining']==0
names=['uruguay_confirmation_20261111','spain_registration_20261111','spain_retained_witness_20261111',
       'spain_metadata_capacity_20261111','spain_metadata_reconcile_20261111','spain_confirmation_verify_20261111',
       'uruguay_confirm_tests_20261111','uruguay_confirm_tests_r2_20261111']
owners=[]
for name in names:
    p=E/(name+'_owner.result.json'); v=read(p)
    assert v['accounting']['active_processes']==0 and not any(x['result']==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,
                       peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
used=sum(v['seconds'] for v in owners); remaining=round(625.8-used,2); assert remaining>0
approval=B/'uruguay_confirmation_20261111/out/APPROVAL.json'; a=read(approval)
assert a['admitted_area_km2']==7254.796875 and read(B/'spain_confirmation_verify_20261111/out/REPORT.json')['passed']
tests=read(B/'uruguay_confirm_tests_r2_20261111/out/TESTS.json')
assert tests['passed'] and tests['tests_run']==309 and not tests['skipped']
O=B/'uruguay_confirmation_checkpoint_20261111'; O.mkdir()
stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names)
wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md',
      'ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md',
      'ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):
    shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - Uruguay plates confirmed; Spanish checks retained.** Author: "go ahead and proceed" confirms the two final '
    'Uruguay plates and exact 334.600000 km2 addition. A1 now admits 7,254.796875 km2 across eight sources; deficit 519.203125 km2 '
    'before selection losses, USGS 88.44 percent. Original masks/heights are preserved; the addition has its own registered frame. '
    'Approval: evidence/LP_R04_20261025/uruguay_confirmation_20261111/out/APPROVAL.json. Two same-centre Spanish 30 km grids '
    'retain 1,800 km2 raw support, none newly admitted. Native-phase, exact nested readback and old-delivery comparisons pass; '
    'local lineage, imagery, exclusions and confirmation remain. Guadalete has 558 zero and 48 negative cells needing screening. '
    f'All eight owners are closed; {remaining:.2f} owned seconds remain. Layouts 109/109, zero remain; attempts 7/14. '
    'Standard local suite: 309 tests, zero skips; the earlier timed-dump native crash remains unresolved and retained. '
    'Current record and proposed three-layout next step: ChatGPT/world_model/URUGUAY_CONFIRMATION_SPAIN_CHECKS_2026-11-11.md. '
    'No composition, fitting, applied DSM weights, other footprint move or stereo production.')
for rel in docs:
    p=R/rel; raw=p.read_bytes(); bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    assert b'Uruguay plates confirmed; Spanish checks retained' not in raw
    nl='\r\n' if b'\r\n' in raw else '\n'
    extra=''
    if rel.endswith('LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md'):
        extra='\n\n**Source-check lesson:** Match exact advertised catalogue identifiers, keep empty selections visible, and distinguish returned pixel phase/value precision from source lineage and accuracy. Freeze complete records before inventory hashes. A timed diagnostic crash is retained separately from a later standard-suite pass.'
    publish(p,bom+(pointer+extra+'\n\n').replace('\n',nl).encode()+raw[len(bom):])
p=R/'README.md'; raw=p.read_bytes(); text=raw.decode('utf-8-sig')
old=next(line for line in text.splitlines() if line.startswith('Current source-support checkpoint:'))
new=('Current source-support checkpoint: the author [confirmed the Uruguay addition](ChatGPT/world_model/URUGUAY_CONFIRMATION_SPAIN_CHECKS_2026-11-11.md). '
     'A1 now admits 7,254.796875 km2 across eight examples, with 519.203125 km2 still missing before selection losses and USGS supplying 88.44 percent. '
     'Two wider Spanish grids are retained for qualification; their 1,800 km2 raw capacity is not admitted. Three further review layouts need allowance. '
     'This is source-bank preparation for the generated 50 m Lishan/Palantine plate.')
publish(p,text.replace(old,new).encode())
record=R/'ChatGPT/world_model/URUGUAY_CONFIRMATION_SPAIN_CHECKS_2026-11-11.md'; body=record.read_bytes()
summary=dict(written_utc=stamp,owners_charged=8,owned_seconds=used,remaining_seconds=remaining,layouts_used=0,layouts_remaining=0,
    terrain_attempts_used=0,tests=309,skips=0,failed_test_owner_retained=True,admitted_area_km2=7254.796875,
    newly_admitted_area_km2=334.6,newly_admitted_spain_km2=0,shortfall_km2=519.203125,approval=str(approval),approval_sha256=sha(approval))
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names:
    files.update((B/name).rglob('*')); files.update(E.glob(name+'_owner.*'))
files.update(O.rglob('*'))
for name in ['uruguay_confirmation_20261111.py','spain_registration_20261111.py','spain_retained_witness_20261111.py',
             'spain_metadata_capacity_20261111.py','spain_metadata_reconcile_20261111.py','verify_spain_confirmation_20261111.py']:
    files.add(S/name)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json'; sp=O/'CHECKPOINT.json'; size=0; charge=0
for _ in range(16):
    tail=(f'\nFinal local result: standard v5 completed all 309 tests with zero skips in {tests["seconds"]:.3f} seconds; Clarabel imported and user-site disabled. '
          f'All eight owners are closed. No new layouts or terrain attempts.\n\n'
          f'Wall-clock spent: {wall:.2f} seconds from first owner to scientific close; later Git/CI excluded.\n'
          f'Compute and disk consumed: {used:.6f} owned seconds; {charge:,} retained bytes. Remaining: {remaining:.2f} seconds and {323159006-charge:,} bytes.\n'
          f'Files added/accounted: {len(entries)+2} paths or versions; zero layouts added, zero remain. File counts are audit information.\n'
          'Product value: confirmed Uruguay support, a 519.203125 km2 measured deficit, registered Spanish capacity and a bounded review request toward the 50 m Lishan/Palantine plate.\n')
    publish(record,body+tail.encode())
    e=next(e for e in entries if e['path']==str(record)); e.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=323159006-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode()
    se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
    total=sum(e['bytes'] for e in entries)+len(sr)+size
    inventory=dict(written_utc=stamp,kind='uruguay-confirmation-spain-checks',files=entries+[se],inventory_bytes=size,
        new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[],
        note='Raw grids, metadata, failed transfers/test, scripts, complete final prose and pre-close snapshots charged. Historical source arrays read only.')
    save(ip,inventory); actual=ip.stat().st_size
    if actual==size and total==charge: break
    size=actual; charge=sum(e['bytes'] for e in entries)+len(sr)+actual
else: raise AssertionError('Inventory did not stabilize')
publish(sp,sr); assert 0<charge<323159006
j['owners'].extend(owners); j['new_owned_seconds']+=used
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used; fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2); cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2); al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge; j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge; cl['new_output_bytes_remaining']-=charge; al['new_output_bytes_remaining_at_record']-=charge
j['status']='URUGUAY_CONFIRMED_SPANISH_CAPACITY_HELD'; j['written_utc']=stamp
j['current_qualified_A1_bank']=dict(approval=str(approval),sha256=sha(approval),admitted_area_km2=a['admitted_area_km2'],
    source_areas_km2=a['source_areas_km2'],provider_areas_km2=a['provider_areas_km2'],source_count=8,production_ready=False)
j['uruguay_confirmation_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),owners=owners)
j['qualification_round_20261110']['current_admitted_area_km2']=a['admitted_area_km2']
j['qualification_round_20261110']['next']='Spanish qualification and three new review layouts subject to allowance; see URUGUAY_CONFIRMATION_SPAIN_CHECKS_2026-11-11.md. No composition or fitting.'
free=shutil.disk_usage(R).free; assert free>=j['min_free_bytes']; save(lp,j)
ret['new_payload_bytes_since_audit']+=charge; ret['current_free_disk_bytes']=free; ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp))
save(rp,ret); print(json.dumps(summary,indent=2))
