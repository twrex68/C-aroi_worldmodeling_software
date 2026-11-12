"""Close author-confirmed Spanish additions and the completed local suite.

REUSE CHECK: close_uruguay_confirmation_20261111 and close_gedi_batches r2
provide approval-chain updates, owner accounting, snapshots, atomic writes
and fixed-point byte inventories. This closes only the authorized addition.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'; S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    t=p.with_name(p.name+'.confirmation-close.tmp')
    with t.open('xb') as f:f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b''; raw=json.dumps(v,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:raw=raw.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw.encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'; j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==689 and cl['owned_seconds_remaining']==278.97 and cl['new_output_bytes_remaining']==177209079
ap=B/'spain_confirmation_20261111/out/APPROVAL.json'; approval=read(ap); tests=read(B/'spain_confirmed_tests_20261111/out/TESTS.json')
assert approval['admitted_area_km2']==7559.235 and tests['passed'] and tests['tests_run']==309 and not tests['skipped']
names=['spain_confirmation_20261111','spain_confirmed_tests_20261111']; owners=[]
for name in names:
    p=E/(name+'_owner.result.json'); v=read(p); assert v['state']=='WORKER_EXITED' and v['accounting']['active_processes']==0
    assert not any(x['result']==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
used=sum(v['seconds'] for v in owners); remaining=round(278.97-used,2)
O=B/'spain_confirmation_checkpoint_20261111'; O.mkdir(); stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names); wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md','ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - Spanish source masks CONFIRMED; complete local suite passed.** Author replies: "Confirm both masks" and "Approve 240 seconds". '
    'Exact additions: Cordoba 117.905000 km2 and Guadalete 186.533125 km2. A1 now admits 7,559.235000 km2 across eight distinct sources, short by 214.765000 km2 before selection losses; USGS supplies 84.878918 percent. '
    'Original masks, source heights and the Uruguay addition remain separate and unchanged. All 309 local tests passed, zero skips, with the actual Clarabel import; prior timeouts remain retained and unexplained. '
    f'Both owners are closed; {remaining:.2f} owned seconds remain. Layouts 112/112, attempts 7/14. '
    'Approval: evidence/LP_R04_20261025/spain_confirmation_20261111/out/APPROVAL.json. Record: ChatGPT/world_model/SPANISH_CONFIRMATION_INTEGRATION_2026-11-11.md. '
    'Publication is released after repository checks; CI/PR status is recorded separately. Next: measured usable-area gap, then explicit 50 m whole-unit integration. No composition, fitting, applied DSM weights or new layouts.')
for rel in docs:
    p=R/rel; raw=p.read_bytes(); bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''; publish(p,bom+pointer.encode()+b'\n\n'+raw[len(bom):])
p=R/'README.md'; raw=p.read_bytes(); text=raw.decode('utf-8-sig'); old=next(line for line in text.splitlines() if line.startswith('Current source-support checkpoint:'))
new=('Current source-support checkpoint: [both Spanish additions are confirmed](ChatGPT/world_model/SPANISH_CONFIRMATION_INTEGRATION_2026-11-11.md). '
    'A1 admits 7,559.235000 km2 across eight examples, short by 214.765000 km2 before selection losses, with USGS supplying 84.878918 percent. '
    'The exact registered masks and original source heights are preserved. The complete local suite passes all 309 tests with zero skips. '
    'The next test-plate work is sufficient qualified usable area with selection margin, then explicit whole-unit 50 m integration and a measured execution plan; source admission is not generated-terrain acceptance.')
text=text.replace(old,new).replace('The next test-plate gates remain Spanish mask confirmation, the measured source-area shortfall, complete local tests, and explicit whole-unit 50 m profile integration.','The next test-plate gates are the measured source-area shortfall and explicit whole-unit 50 m profile integration; the Spanish masks are confirmed and the complete local suite has passed.')
publish(p,(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.encode())
record=R/'ChatGPT/world_model/SPANISH_CONFIRMATION_INTEGRATION_2026-11-11.md'
extra=('\n## Verified close\n\n'+pointer+'\n\n'
    'The mask receipt independently recounts the saved additions and checks both original source frames, all eight original masks, the separate Uruguay addition, and the exact two plate hashes. '
    'The full unchanged v5 suite reports 309 tests, zero failures, zero errors and zero skips in 53.533254 seconds including dependency/discovery overhead. '
    'Its owner closes in 54.049053 seconds with zero active processes; the mask owner closes in 0.511113 seconds. '
    'Earlier 80/60-second timeouts are not relabelled as successful or attributed to a cause this run did not establish. The completed report is spain_confirmed_tests_20261111/out/TESTS.json. '
    'No production source code or test assertions changed during this continuation. Repository publication and exact-commit CI are the next steps; their results will be saved in a separate publication record.\n')
body=record.read_bytes()+extra.encode(); publish(record,body)
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names:files.update((B/name).rglob('*')); files.update(E.glob(name+'_owner.*'))
files.update((B/'spain_confirmation_approval_20261111').rglob('*')); files.update(O.rglob('*'))
for name in ['approve_spain_confirmation_20261111.py','spain_confirmation_20261111.py']:files.add(S/name)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json'; sp=O/'CHECKPOINT.json'; size=charge=0
summary=dict(written_utc=stamp,owners_charged=2,owned_seconds=used,remaining_seconds=remaining,admitted_area_km2=7559.235,newly_admitted_km2=304.438125,shortfall_km2=214.765,distinct_sources=8,usgs_percent=approval['usgs_percent'],complete_local_suite_passed=True,tests=309,skips=0,layouts_used=0,terrain_attempts_used=0,remote_publication_pending=True)
for _ in range(16):
    tail=(f'\nWall-clock spent: {wall:.2f} seconds from first owner to evidence close; preparation and later Git/CI excluded.\n'
        f'Compute and disk consumed: {used:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} owned seconds and {177209079-charge:,} output bytes.\n'
        f'Files added/accounted: {len(entries)+2} paths or versions; zero new layouts or terrain attempts.\n'
        'Product value: 304.438125 km2 of author-confirmed additional donor support and a completed full local suite, reducing the source deficit before whole-unit 50 m integration.\n')
    publish(record,body+tail.encode()); ent=next(v for v in entries if v['path']==str(record)); ent.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=177209079-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode(); se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest()); total=sum(v['bytes'] for v in entries)+len(sr)+size
    inv=dict(written_utc=stamp,kind='confirmed-spanish-source-additions',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[])
    save(ip,inv); actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual; charge=sum(v['bytes'] for v in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr); assert 0<charge<177209079
j['owners'].extend(owners); j['new_owned_seconds']+=used; j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']; j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used; fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']; cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2); cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2); al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge; j['new_payload_inventories'].append(str(ip)); cl['new_output_bytes_this_cycle']+=charge; cl['new_output_bytes_remaining']-=charge; al['new_output_bytes_remaining_at_record']-=charge
j['current_qualified_A1_bank']=dict(approval=str(ap),sha256=sha(ap),admitted_area_km2=approval['admitted_area_km2'],source_areas_km2=approval['source_areas_km2'],provider_areas_km2=approval['provider_areas_km2'],source_count=8,production_ready=False)
j['status']='SPANISH_ADDITIONS_CONFIRMED_FULL_SUITE_PASSED_PUBLICATION_RELEASED'; j['written_utc']=stamp; j['spain_confirmation_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),approval=str(ap),owners=owners)
j['qualification_round_20261110']['next']='Spanish additions confirmed; remaining usable-area deficit 214.765 km2 before selection losses. Complete checked publication, close area gap with margin, then explicit whole-unit 50 m profile binding. No composition/fitting release.'
free=shutil.disk_usage(R).free; assert free>=j['min_free_bytes']; save(lp,j)
ret['new_payload_bytes_since_audit']+=charge; ret['current_free_disk_bytes']=free; ret['written_utc']=stamp; ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp)); save(rp,ret)
print(json.dumps(summary,indent=2))
