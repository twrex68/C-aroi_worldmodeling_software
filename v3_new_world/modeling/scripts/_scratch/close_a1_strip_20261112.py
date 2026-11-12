"""Close approved source round, retaining failures and exact pending masks.
Reuse the existing immutable snapshots and fixed-point retention accounting.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    t=p.with_name(p.name+'.strip-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=json.dumps(v,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:raw=raw.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+raw.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==695 and cl['owned_seconds_remaining']==5502.98 and cl['new_output_bytes_remaining']==6158232080
names=[p.name.removesuffix('_owner.result.json') for p in sorted(E.glob('a1_*20261112_owner.result.json'))]
assert len(names)>=17;owners=[]
for name in names:
    p=E/(name+'_owner.result.json');v=read(p);assert v['state'] in ('WORKER_EXITED','WORKER_FAILURE') and v['accounting']['active_processes']==0
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
tests=read(B/'a1_strip_tests_retry_20261112/out/TESTS.json');failed=read(B/'a1_strip_tests_20261112/out/TESTS.json')
verify=read(B/'a1_strip_verify_20261112/out/REPORT.json');masks=read(B/'a1_strip_masks_final_20261112/out/REPORT.json');plates=read(B/'a1_strip_plates_20261112/out/REPORT.json')
assert tests['passed'] and tests['tests_run']==309 and not tests['skipped'] and not failed['passed'] and verify['passed']
assert masks['proposed_addition_km2']==219.06125 and plates['layouts']==2
for row in plates['plates']:assert sha(R/row['path'])==row['sha256']
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
used=sum(o['seconds'] for o in owners);remaining=round(5502.98-used,2);assert used<1200 and remaining>0
O=B/'a1_strip_checkpoint_20261112';O.mkdir();stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names);wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**12 November - Spanish gap-closing proposals verified; exact mask confirmation pending.** The approved staged source round proposes Cordoba +32.522500 km2 and Guadalete +186.538750 km2, total 219.061250 km2. If confirmed, A1 reaches 7,778.296250 km2, only 4.296250 km2 above unit-1 before selection losses; USGS becomes 82.488461 percent. Current admission remains 7,559.235000 km2, USGS 84.878918 percent, eight examples. All requests stayed inside the two approved 50 km windows. Original sources and accepted masks are unchanged; independent raw-image, registered-mask and non-overlap checks pass. '
    f'All {len(names)} owners are closed; {remaining:.2f} owned seconds remain. Three layouts charged, 115/120, five remain; attempts 7/14. '
    'The unchanged full suite passes 309 tests, zero skips, on its isolated four-CPU retry; the first run had one child-start timing assertion failure and is retained. Exact plates, areas, limitations and next gates: ChatGPT/world_model/A1_STRIP_QUALIFICATION_2026-11-12.md. No further resource approval is needed now. Source-mask confirmation precedes usable-area integration; arrangement confirmation still precedes fitting. No new admission, composition, fitting or applied DSM weights.')
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';publish(p,bom+pointer.encode()+b'\n\n'+raw[len(bom):])
p=R/'README.md';raw=p.read_bytes();text=raw.decode('utf-8-sig');line=next(x for x in text.splitlines() if x.startswith('Current source-support checkpoint:'))
replacement=('Current source-support checkpoint: A1 currently admits 7,559.235000 km2 across eight examples, short by 214.765000 km2 before selection losses. '
    '[The verified Spanish mask proposals](ChatGPT/world_model/A1_STRIP_QUALIFICATION_2026-11-12.md) add 219.061250 km2 if confirmed, reaching 7,778.296250 km2 with only 4.296250 km2 gross surplus. USGS concentration would fall from 84.878918 to 82.488461 percent. '
    'Exact source masks still need author confirmation; then measure actual registered single-use selection support and prepare the whole-unit 50 m arrangement and launch preflight. Arrangement confirmation precedes fitting. '
    'The staged processing, storage and eight-layout allowance is approved; five layouts remain. Original source heights and all previous accepted masks are preserved. The unchanged complete suite passes 309 tests with zero skips on an isolated retry; the earlier child-start assertion failure remains recorded. Source admission and green tests do not accept generated terrain.')
publish(p,(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.replace(line,replacement).encode())
record=R/'ChatGPT/world_model/A1_STRIP_QUALIFICATION_2026-11-12.md';body=record.read_bytes()+('\n## Verified checkpoint\n\n'+pointer+'\n\nThe complete four-CPU retry passed without code or assertion changes. The first failure remains unexplained beyond its observed four-second child-ready timeout; concurrency or startup timing is a hypothesis. Final author plates were visually inspected. Repository publication follows the required content/diff checks; the GitHub PR records remote CI and merge status separately.\n').encode();publish(record,body)
(O/'PR_BODY.md').write_text('Closes the gross A1 source-area gap conditionally with two exact Spanish mask proposals: Cordoba +32.5225 km2 and Guadalete +186.53875 km2. Confirmation would leave only 4.29625 km2 above the basin area, so actual single-use selection support remains a gate. No new area is admitted or terrain fitted.\n\nRecords the approved staged allowance, bounded same-window acquisition, conservative exclusions, exact plate hashes and source custody. README and handoff pointers identify the next source-confirmation and arrangement gates.\n\nValidation: independent saved-mask, raw-image, physical non-overlap and original-source checks; 309 local tests, zero skips, on the unchanged isolated retry. The first run had one four-second child-start readiness failure and remains retained. Large imagery/rasters stay local, hash-bound to these reports.\n',encoding='utf-8')
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names:files.update((B/name).rglob('*'));files.update(E.glob(name+'_owner.*'))
files.update((B/'a1_staged_approval_20261112').rglob('*'));files.update(O.rglob('*'));files.update(S.glob('*a1*20261112.py'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=len(owners),owned_seconds=used,remaining_seconds=remaining,admitted_area_km2=7559.235,proposed_addition_km2=219.06125,
    hypothetical_admitted_km2=7778.29625,gross_surplus_if_confirmed_km2=4.29625,current_usgs_percent=84.87891797251972,hypothetical_usgs_percent=82.48846108169255,
    newly_admitted_km2=0,layouts_used=3,layouts_remaining=5,terrain_attempts_used=0,tests=309,skips=0,earlier_test_failure_retained=True,source_confirmation='PENDING',resource_approval='APPROVED')
for _ in range(16):
    tail=(f'\nWall-clock spent: {wall:.2f} seconds from first owner to checkpoint; preparation and later Git/CI excluded.\nCompute and disk consumed: {used:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {6158232080-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; three layouts, zero terrain attempts.\nProduct value: two verified source-confirmation plates conditionally close the gross area gap and expose the narrow selection margin before the 50 m unit arrangement.\n')
    publish(record,body+tail.encode());entry=next(e for e in entries if e['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=6158232080-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(e['bytes'] for e in entries)+len(sr)+size
    inv=dict(written_utc=stamp,kind='a1-strip-qualification',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[])
    save(ip,inv);actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(e['bytes'] for e in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert 0<charge<750000000
j['owners'].extend(owners);j['new_owned_seconds']+=used;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
cl['comparison_layouts_used_cumulative']+=3;cl['comparison_layouts_remaining']-=3;j['new_layouts']+=3
cl['layout_note']+=' | 12 Nov Spanish gap: one internal screening contact and two final exact-mask author plates, three charged; five remain.'
j['status']='A1_GROSS_GAP_CLOSING_MASK_PROPOSALS_AWAIT_CONFIRMATION';j['written_utc']=stamp
j['a1_strip_checkpoint_20261112']=dict(inventory=str(ip),summary=str(sp),record=str(record),mask_report=str(B/'a1_strip_masks_final_20261112/out/REPORT.json'),plates_report=str(B/'a1_strip_plates_20261112/out/REPORT.json'),source_confirmation='PENDING')
j['qualification_round_20261110']['current_admitted_area_km2']=7559.235
j['qualification_round_20261110']['next']='Confirm exact Cordoba +32.522500 and Guadalete +186.538750 km2 masks; then measure single-use selectable coverage, bind the 50 m unit and present arrangement before fitting. Gross surplus if confirmed is only 4.296250 km2; no more acquisition without a measured remaining shortfall.'
free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret)
print(json.dumps(summary,indent=2))
