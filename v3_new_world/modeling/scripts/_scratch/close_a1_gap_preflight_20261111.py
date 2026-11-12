"""Reconcile bounded gap checks and preserve the pending resource decision.

REUSE CHECK: close_spain_confirmation_20261111 supplies owner reconciliation,
immutable before-state snapshots and fixed-point payload accounting. Extend
that administrative pattern for this diagnostic; do not change source masks.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    t=p.with_name(p.name+'.gap-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=json.dumps(v,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:raw=raw.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==691 and cl['owned_seconds_remaining']==224.41 and cl['new_output_bytes_remaining']==171293220
names=['a1_gap_preflight_20261111','a1_gap_strips_20261111','a1_gap_verify_20261111','a1_gap_tests_20261111'];owners=[]
for name in names:
    p=E/(name+'_owner.result.json');v=read(p)
    assert v['state']=='WORKER_EXITED' and v['accounting']['active_processes']==0
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
tests=read(B/'a1_gap_tests_20261111/out/TESTS.json');verify=read(B/'a1_gap_verify_20261111/out/REPORT.json')
assert tests['passed'] and tests['tests_run']==309 and not tests['skipped'] and verify['passed']
assert verify['new_raw_strip_km2']==1004 and verify['newly_admitted_km2']==0
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
used=sum(o['seconds'] for o in owners);remaining=round(224.41-used,2);assert remaining>0
O=B/'a1_gap_checkpoint_20261111';O.mkdir();stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names);wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - A1 gap preflight and staged allowance request.** Two smaller Spanish strips retain 1,004 km2 of new raw support; independent 4,800-cell overlaps per source match exactly. Full 50 km requests and the Guadalete overview timed out; failures remain retained. Cordoba overview is inspected. No new source area is admitted: A1 remains 7,559.235000 km2, short by 214.765000 km2 before selection losses, USGS 84.878918 percent. Unused Uruguay support has only a 160.652500 km2 upper bound after existing screens. Legacy 6 km square contexts do not fit several accepted masks; the whole-unit observed-context/single-use binding remains required. '
    f'All 309 local tests pass, zero skips; four owners closed, {remaining:.2f} owned seconds remain. Layouts 112/112, attempts 7/14. '
    'Requested, not yet approved: +5,400 seconds, +6 GB, +8 layouts for staged source qualification, whole-unit integration and a conditional first 50 m unit. Exact mask and arrangement confirmations still precede fitting. Record: ChatGPT/world_model/A1_GAP_AND_50M_PREFLIGHT_2026-11-11.md.')
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';publish(p,bom+pointer.encode()+b'\n\n'+raw[len(bom):])
p=R/'README.md';raw=p.read_bytes();text=raw.decode('utf-8-sig');marker='Current source-support checkpoint:'
line=next(x for x in text.splitlines() if x.startswith(marker))
addition=(' [The remaining-area preflight](ChatGPT/world_model/A1_GAP_AND_50M_PREFLIGHT_2026-11-11.md) retains 1,004 km2 of additional raw Spanish support, still awaiting qualification. A staged processing/storage/layout allowance is proposed for source confirmation and the first complete 50 m test unit; gross area does not establish single-use selectable coverage.')
publish(p,(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.replace(line,line+addition).encode())
record=R/'ChatGPT/world_model/A1_GAP_AND_50M_PREFLIGHT_2026-11-11.md';body=record.read_bytes()+('\n## Verified checkpoint\n\n'+pointer+'\n\nIndependent saved-mask and strip checks pass. The unchanged complete v5 suite passes 309 tests with zero failures, errors or skips and a real Clarabel import. No production code, source heights or accepted masks changed. The resource question remains pending; repository publication of this completed preflight is separately authorized.\n').encode()
publish(record,body)
pr=('Checks the remaining A1 gap before further source spending. Reuses retained Uruguay masks and finds at most 160.6525 km2 after existing screens, insufficient for the 214.765 km2 deficit. Smaller registered Spanish strip requests retain 1,004 km2 of raw additional coverage after large requests timed out; independent overlaps match exactly. No new area is admitted.\n\nRecords the legacy rectangular-context limitation and a proposed staged 90-minute, 6-GB, eight-layout allowance toward the first complete 50 m unit. Source-mask and arrangement confirmation remain gates.\n\nValidation: independent mask/strip arithmetic, coordinates and hashes; complete local suite 309 tests with zero skips; unchanged accepted source identities. Partial downloads remain local and charged.\n')
(O/'PR_BODY.md').write_text(pr,encoding='utf-8')
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names:files.update((B/name).rglob('*'));files.update(E.glob(name+'_owner.*'))
files.update(O.rglob('*'))
for name in ['a1_gap_preflight_20261111.py','a1_gap_strips_20261111.py','verify_a1_gap_preflight_20261111.py']:files.add(S/name)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=4,owned_seconds=used,remaining_seconds=remaining,new_raw_spanish_km2=1004,admitted_area_km2=7559.235,shortfall_km2=214.765,newly_admitted_km2=0,layouts_used=0,terrain_attempts_used=0,tests=309,skips=0,resource_request=dict(status='PENDING',additional_owned_seconds=5400,additional_output_bytes=6000000000,additional_layouts=8))
for _ in range(16):
    tail=(f'\nWall-clock spent: {wall:.2f} seconds from first owner to checkpoint; preparation and later Git/CI excluded.\nCompute and disk consumed: {used:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {171293220-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; zero new layouts or terrain attempts.\nProduct value: 1,004 km2 of verified raw extension coverage, a measured Uruguay upper bound, and a bounded staged route to the 50 m test plate.\n')
    publish(record,body+tail.encode());entry=next(e for e in entries if e['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=171293220-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(e['bytes'] for e in entries)+len(sr)+size
    inv=dict(written_utc=stamp,kind='a1-gap-preflight',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[])
    save(ip,inv);actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(e['bytes'] for e in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert 0<charge<171293220
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['status']='A1_GAP_PREFLIGHT_STAGED_ALLOWANCE_PENDING';j['written_utc']=stamp;j['a1_gap_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),record=str(record),resource_request=summary['resource_request'])
j['qualification_round_20261110']['current_admitted_area_km2']=7559.235
j['qualification_round_20261110']['next']='Qualify retained Spanish strips; new raw support 1004 km2, no new admission. Staged +5400 seconds/+6 GB/+8 layouts awaits author approval. Then confirmed masks, single-use 50 m binding and arrangement before a gated first-unit fit.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
