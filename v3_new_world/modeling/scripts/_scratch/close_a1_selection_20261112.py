"""Close confirmed-source integration with immutable owner and byte receipts.
REUSE CHECK: close_a1_expansion_20261112 atomic publication and fixed-point
inventory. Actual start-record work/output paths include the short cache roots.
"""
from pathlib import Path
from datetime import datetime,timezone
import json,hashlib,os,shutil
R=Path(__file__).resolve().parents[4];E=R/'ChatGPT/world_model/evidence';B=E/'LP_R04_20261025';S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def publish(p,raw):
    t=p.with_name(p.name+'.selection-close.tmp')
    with t.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(t,p)
def save(p,value):
    old=p.read_bytes() if p.exists() else b'';s=json.dumps(value,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:s=s.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+s.encode())
lp=B/'repair25_approved_cycle_20261101.json';rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';j,ret=read(lp),read(rp);fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert len(j['owners'])==728 and cl['owned_seconds_remaining']==4542.47 and cl['new_output_bytes_remaining']==5835434684
names=[p.name.removesuffix('_owner.result.json') for p in sorted(E.glob('a1_selection*20261112_owner.result.json'))];assert len(names)==9;owners=[];files=set()
for name in names:
    p=E/(name+'_owner.result.json');v=read(p);assert v['state'] in ('WORKER_EXITED','WORKER_FAILURE') and v['accounting']['active_processes']==0
    assert not any(r['result']==str(p) for r in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
    start=read(E/(name+'_owner.start.json'))
    for root in (Path(start['work']).parent,B/name):
        assert root.is_relative_to(B);files.update(root.rglob('*'))
    files.update(E.glob(name+'_owner.*'))
tests=read(B/'st12/out/TESTS.json');assert tests['passed'] and tests['tests_run']==314 and not tests['skipped']
for row in tests['test_sources']:assert sha(R/'ChatGPT/world_model'/row['path'])==row['sha256']
approval_path=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';approval=read(approval_path);census_path=B/'sc12/out/REPORT.json';census=read(census_path);verify_path=B/'a1_selection_verify_20261112/out/REPORT.json';verify=read(verify_path)
assert verify['passed'] and verify['approval_sha256']==sha(approval_path) and verify['census_sha256']==sha(census_path)
assert approval['admitted_area_km2']==8133.145625 and census['distinct_sources']==8
owned=sum(row['seconds'] for row in owners);preowner=2.;used=owned+preowner;remaining=round(4542.47-used,2);integration_used=117.134005+used;assert integration_used<900
O=B/'a1_selection_checkpoint_20261112';O.mkdir();stamp=datetime.now(timezone.utc).isoformat();first=min(datetime.fromisoformat(read(E/(name+'_owner.start.json'))['written_utc']) for name in names);wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**12 November - Kansas mask CONFIRMED; registered source selection checkpoint.** Author: "Confirm Kansas mask". A1 admission is 8,133.145625 km2 across eight sources, USGS 83.252490 percent. Exact accepted frame heights, masks and registration independently verify. Eleven registered groups remain eight Earth examples. Existing 48-cell contexts yield 1,339.861875 km2 safe-centre union under v128, or 7,260.999375 km2 with excluded context unavailable; neither is an exhaustive target-coverage bound. The tested v129 successor removes only the full eligible-rectangle refusal, preserving complete observed cores and exact sampling checks; the pinned v127 chain remains unchanged. Physical single use, multi-frame source binding, exact 50 m support selection, receiving/course controls and actual basin coverage remain unresolved before arrangement review and fitting. '
    f'All nine owners closed; failures and two pre-owner seconds charged. {remaining:.2f} owned seconds remain; full suite 314 tests, zero skips. No layout or terrain attempt used: 116/120 layouts, four remain, attempts 7/14. '
    'Exact approval: evidence/LP_R04_20261025/a1_selection_confirmation_20261112/out/APPROVAL.json. Work record: ChatGPT/world_model/A1_SELECTION_2026-11-12.md. No additional resource or source-footprint approval is requested at this checkpoint; no arrangement, fit or new acquisition was run.')
for rel in docs:
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n';publish(p,bom+pointer.encode()+nl*2+raw[len(bom):])
p=R/'README.md';raw=p.read_bytes();text=raw.decode('utf-8-sig');line=next(s for s in text.splitlines() if s.startswith('Current source-support checkpoint:'))
new=('Current source-support checkpoint: [Kansas is confirmed and source-selection checks are recorded](ChatGPT/world_model/A1_SELECTION_2026-11-12.md). A1 admission is 8,133.145625 km2 across eight examples, USGS 83.252490 percent. Accepted heights/masks verify exactly. Eleven registered grids remain eight logical sources. The v129 observed-context correction passes real-sampler regressions and the full 314-test suite, zero skips; the historical production chain stays pinned. Actual single-use coverage, multi-frame binding, exact 50 m stencil support, receiving/course controls and arrangement confirmation still precede fitting. Four layouts remain; no new resources or downloads are requested at this checkpoint.')
publish(p,(b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+text.replace(line,new).encode())
record=R/'ChatGPT/world_model/A1_SELECTION_2026-11-12.md'
totals={}
for row in verify['rows']:
    vals=totals.setdefault(row['source'],[0.,0.,0.]);vals[0]+=row['admitted_km2'];vals[1]+=row['strict_km2'];vals[2]+=row['observed_km2']
table='\n\n| Source | Admitted km2 | v128 context-centre union km2 | Masked-context centre union km2 |\n|---|---:|---:|---:|\n'
table+=''.join(f'| {name} | {values[0]:.6f} | {values[1]:.6f} | {values[2]:.6f} |\n' for name,values in sorted(totals.items()))
body=record.read_bytes()+('\n## Verified checkpoint\n\n'+pointer+table+'\nProvider totals: USGS 6,771.046250 km2, LINZ 180.000000 km2, Uruguay 478.600000 km2, Spain 703.499375 km2. Gross surplus against the 7,774 km2 planning unit is 359.145625 km2, before exact sampling, complete-core selection and physical nonreuse. Four of five original large grids are USGS 3DEP. No count or variety expansion is inferred.\n\nThe confirmation binds the prior exact plate, mask and source-grid hashes. Full local suite: '+str(tests['tests_run'])+' tests, zero skips, '+f"{tests['seconds']:.3f}"+' seconds. The new tests include a demonstrated v128 refusal on complete cores with unavailable context, poison invariance, unchanged complete-context output and retained refusal gates. No scientific acceptance follows from these code checks.\n\nRemaining staged integration time: '+f'{900-integration_used:.6f}'+' seconds. The conditional terrain and final-review reservations remain untouched by this checkpoint. Four review layouts remain, to use when actual arrangement evidence is ready. No author question is pending for the exact Kansas mask, which is now confirmed.\n').encode()
publish(record,body)
(O/'PREOWNER_FAILURES.txt').write_text('One second: the initial short-cache owner launch refused non-sibling work/output paths, before starting a worker.\nOne second: the first v129 patcher AST comparison included changed docstrings and stopped before writing the successor; comparison corrected to exclude docstrings. This is conservative charged launch/setup time, not terrain execution.\n',encoding='utf-8')
save(O/'CENSUS_SUMMARY.json',dict(approval_sha256=sha(approval_path),census_path=str(census_path.relative_to(R)),census_sha256=sha(census_path),verification_sha256=sha(verify_path),groups=verify['rows'],admitted_km2=8133.145625,strict_context_union_safe_km2=1339.861875,observed_context_union_safe_km2=7260.999375,target_arrangement=False,production_chain_changed=False))
(O/'PR_BODY.md').write_text('Records the author-confirmed Kansas mask: A1 now admits 8,133.145625 km2 across eight sources, with USGS at 83.252490%. Original accepted heights and masks remain unchanged.\n\nAn independently checked source census exposed a full-rectangle rejection in the existing observed-context path. Versioned v129 allows excluded context to remain unavailable while retaining complete-core and exact sampler checks; fully observed cases match v128 bit for bit. The pinned historical chain stays unchanged.\n\nValidation: independent saved-frame registration, complete-tree and direct context-union checks; five real-sampler regressions; complete local suite 314 tests, zero skips. Failed import/cache launches and one corrected test fixture are retained and charged. No layout, acquisition, arrangement or fit was run. Physical single use, multi-frame binding, exact 50 m selection and receiving/course controls remain explicit gates.\n',encoding='utf-8')
files.update({record,Path(__file__),R/'ChatGPT/world_model/TESTING.md',R/'ChatGPT/world_model/tests/test_observed_source_context.py',R/'v3_new_world/modeling/scripts/l3_plains_stage_v129.py',R/'v3_new_world/modeling/scripts/_s12_patchers/make_plains_stage_v129.py'})
files.update(R/d for d in docs+['README.md']);files.update(S.glob('a1_selection*20261112.py'));files.update(O.rglob('*'))
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';size=charge=0
summary=dict(written_utc=stamp,owners_charged=9,owned_seconds=owned,preowner_seconds=preowner,total_charged_seconds=used,remaining_seconds=remaining,staged_integration_seconds_used=integration_used,staged_integration_seconds_remaining=900-integration_used,admitted_area_km2=8133.145625,usgs_percent=83.25249002288706,distinct_sources=8,registered_groups=11,layouts_used=0,layouts_remaining=4,terrain_attempts_used=0,tests=314,skips=0,source_mask_confirmation='CONFIRMED',target_coverage='UNPROVEN')
for _ in range(16):
    tail=f'\nWall-clock spent: {wall:.2f} seconds from first owner to checkpoint; preparation and later Git/CI excluded.\nCompute and disk consumed: {used:.6f} charged seconds ({preowner:g} pre-owner); {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {5835434684-charge:,} bytes.\nFiles added/accounted: {len(entries)+2} paths or versions; zero new review layouts or terrain attempts.\nProduct value: confirmed Kansas admission, independently checked source contexts and a tested exclusion-safe placement correction toward the 50 m unit.\n'
    publish(record,body+tail.encode());entry=next(x for x in entries if x['path']==str(record));entry.update(bytes=record.stat().st_size,sha256=sha(record));summary.update(new_bytes=charge,remaining_bytes=5835434684-charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode();se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest());total=sum(x['bytes'] for x in entries)+len(sr)+size
    save(ip,dict(written_utc=stamp,kind='confirmed-source-selection-integration',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[]));actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr);assert charge<1250000000
j['owners'].extend(owners);j['new_owned_seconds']+=owned;j['unowned_failed_launch_seconds']+=preowner;j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds'];j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged'];fp['charged_seconds_this_cycle']+=used;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining'];cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2);cl['owned_seconds_remaining']=remaining;al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['qualification_round_20261110']['next']='Confirmed Kansas mask. Integrate logical-source frames, exact 50 m sample support and physical single use; verify actual basin coverage before arrangement review and fitting.'
j['a1_selection_checkpoint_20261112']=dict(inventory=str(ip),summary=str(sp),approval=str(approval_path),approval_sha256=sha(approval_path),record=str(record),source_mask_approved=True,arrangement_or_fit=False);j['status']='KANSAS_CONFIRMED_SOURCE_SELECTION_INTEGRATION';j['written_utc']=stamp;free=shutil.disk_usage(R).free;assert free>=j['min_free_bytes'];save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['current_free_disk_bytes']=free;ret['written_utc']=stamp;ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));assert ret['new_payload_bytes_since_audit']<50000000000;save(rp,ret);print(json.dumps(summary,indent=2))
