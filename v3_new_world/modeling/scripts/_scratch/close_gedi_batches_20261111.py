"""Close complementary GEDI intake with the existing checkpoint recipe.

REUSE CHECK: close_gedi_expansion_20261111 and close_spain_review_20261111
provide owner reconciliation, immutable snapshots, atomic publication and
fixed-point byte inventories. This is their scoped administrative successor;
no numerical producer or new execution framework is introduced.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'; S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.gedi-close.tmp')
    with tmp.open('xb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v): publish(p,(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp); fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==682 and cl['owned_seconds_remaining']==63.54 and cl['new_output_bytes_remaining']==214324369
assert cl['comparison_layouts_remaining']==0 and j['current_qualified_A1_bank']['admitted_area_km2']==7254.796875
proof=read(B/'gedi_batches_verify_20261111/out/REPORT.json'); intake=read(B/'gedi_batches_intake_r2_20261111/out/REPORT.json')
assert proof['passed'] and sum(b['raw_shots_bit_exact'] for b in proof['batches'])==47955
assert sha(B/'gedi_batches_intake_r2_20261111/out/REPORT.json')==proof['intake_report_sha256']
names=['gedi_batches_intake_20261111','gedi_batches_fields_20261111','gedi_batches_intake_r2_20261111','gedi_batches_verify_20261111']; owners=[]
for name in names:
    p=E/(name+'_owner.result.json'); v=read(p)
    assert v['accounting']['active_processes']==0 and not any(row['result']==str(p) for row in j['owners'])
    assert v['state']==('WORKER_FAILURE' if name==names[0] else 'WORKER_EXITED')
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
used=sum(v['seconds'] for v in owners); unowned=1.0; charged=used+unowned; remaining=round(63.54-charged,2); assert 0<charged<60
O=B/'gedi_batches_checkpoint_20261111'; O.mkdir(); stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names); wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md','ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]): shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - complementary GEDI downloads verified with quality exclusions.** Author approved 60 additional owned seconds for Georgia/Nebraska intake. '
    'All 32 original files and 47,955 unique 2021 observations are verified in their requested boxes. The broad quality screen retains Georgia 3,563 shots on six orbits (one holdout) and Nebraska 5,826 on seven orbits (two holdout). '
    'BEAM0101 lacks elevation_bias_flag for 2,936 and 3,077 observations respectively; those observations remain explicitly marked and excluded from screened results. '
    'Conservative forest-screen counts are 417 and 11, not a cropland acceptance rule. Independent hashes and raw-field readback pass. '
    f'All four owners are closed, failed launch charged; {remaining:.2f} owned seconds remain. Layouts 112/112; attempts 7/14. '
    'A1 remains 7,254.796875 km2. No new admission, weights or fitting. Spanish mask confirmation and the separate 240-second test request remain pending. '
    'Record: ChatGPT/world_model/GEDI_COMPLEMENTARY_INTAKE_2026-11-11.md.')
for rel in docs:
    p=R/rel; raw=p.read_bytes(); bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''; nl=b'\r\n\r\n' if b'\r\n' in raw else b'\n\n'
    assert b'complementary GEDI downloads verified with quality exclusions' not in raw
    publish(p,bom+pointer.encode()+nl+raw[len(bom):])
p=R/'README.md'; raw=p.read_bytes(); anchor=b'Earthdata is an available request route'; index=raw.index(anchor)
paragraph=('The [Georgia and Nebraska GEDI intake](ChatGPT/world_model/GEDI_COMPLEMENTARY_INTAKE_2026-11-11.md) verified 47,955 observations in place. '
    'Quality screens retain 3,563 and 5,826 observations respectively, with missing bias flags explicitly excluded. These are calibration observations, not elevation grids or calibrated terrain corrections; source pairing and independent validation remain.\n\n').encode()
publish(p,raw[:index]+paragraph+raw[index:])
save(O/'PREOWNER_FAILURES.json',dict(failures=[dict(action='Standalone owned_process_v3.py invocation',error='ImportError: attempted relative import with no known parent package',observed_command_wall_seconds=0.2738662,charged_seconds=1.0,correction='Use -m ChatGPT.world_model.owned_process_v3',scientific_worker_started=False)],administrative_sandbox_interpreter_refusal='Approval-record invocation required sandbox escalation; no scientific worker started.'))
record=R/'ChatGPT/world_model/GEDI_COMPLEMENTARY_INTAKE_2026-11-11.md'; body=record.read_bytes()
files={record,Path(__file__),B/'gedi_batches_20261111_config.json'}|{R/d for d in docs+['README.md']}
for name in names: files.update((B/name).rglob('*')); files.update(E.glob(name+'_owner.*'))
files.update((B/'gedi_batches_approval_20261111').rglob('*')); files.update(O.rglob('*'))
for name in ['approve_gedi_batches_20261111.py','gedi_intake_20261111_r3.py','gedi_intake_20261111_r4.py','gedi_field_inventory_20261111.py','verify_gedi_expansion_20261111_r2.py']: files.add(S/name)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
external=[]
for batch in intake['batches']:
    for rec in batch['files']:
        p=Path(batch['source_folder'])/rec['name']; st=p.stat(); assert (st.st_size,st.st_mtime_ns)==(rec['bytes'],rec['mtime_ns'])
        external.append(dict(path=str(p),bytes=rec['bytes'],sha256=rec['sha256'],mtime_ns=rec['mtime_ns'],origin='author-run Earthdata subset; independently hashed in place'))
external_bytes=sum(v['bytes'] for v in external); assert external_bytes==21970314; entries+=external
ip=O/'RETENTION.json'; sp=O/'CHECKPOINT.json'; size=charge=0
summary=dict(written_utc=stamp,owners_charged=4,owned_seconds=used,preowner_failed_seconds=unowned,total_seconds_charged=charged,approved_added_seconds=60,remaining_seconds=remaining,raw_files=32,unique_shots=47955,quality_shots=dict(georgia=3563,nebraska=5826),missing_bias_flag_shots=dict(georgia=2936,nebraska=3077),independent_readback_passed=True,production_suite_rerun=False,external_execution_seconds_known=False,external_bytes=external_bytes,raw_copies_added=0,layouts_used=0,terrain_attempts_used=0,newly_admitted_area_km2=0)
for _ in range(16):
    tail=(f'\nWall-clock spent: {wall:.2f} seconds from first tracked owner to evidence close; preparation and later Git work excluded.\n'
        f'Compute and disk consumed: {used:.6f} owned seconds plus {unowned:.0f} second conservatively charged for the pre-owner launch failure; {charge:,} new bytes including {external_bytes:,} author-downloaded bytes. Author download time unknown.\n'
        f'Files added/accounted: {len(entries)+2} paths or versions; no layouts or terrain attempts. Remaining: {remaining:.2f} owned seconds and {214324369-charge:,} output bytes.\n'
        'Product value: two independently verified complementary calibration batches, with missing quality fields and validation-orbit limitations exposed before terrain correction.\n')
    publish(record,body+tail.encode()); entry=next(v for v in entries if v['path']==str(record)); entry.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=214324369-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode(); se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest())
    total=sum(v['bytes'] for v in entries)+len(sr)+size
    inventory=dict(written_utc=stamp,kind='complementary-gedi-intake',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[],external_bytes=external_bytes,note='Source downloads, failure evidence, scripts, extracted observations, snapshots and final prose charged. No original copies.')
    save(ip,inventory); actual=ip.stat().st_size
    if actual==size and total==charge: break
    size=actual; charge=sum(v['bytes'] for v in entries)+len(sr)+actual
else: raise AssertionError('Inventory did not stabilize')
publish(sp,sr); assert 0<charge<214324369
j['owners'].extend(owners); j['new_owned_seconds']+=used; j['unowned_failed_launch_seconds']+=unowned
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']; j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=charged; fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+charged,2); cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+charged,2); al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-charged,2)
j['new_cycle_payload_bytes']+=charge; j['new_payload_inventories'].append(str(ip)); cl['new_output_bytes_this_cycle']+=charge; cl['new_output_bytes_remaining']-=charge; al['new_output_bytes_remaining_at_record']-=charge
j['status']='COMPLEMENTARY_GEDI_INTAKE_VERIFIED_WITH_MISSING_QUALITY_EXCLUSIONS'; j['written_utc']=stamp
j['gedi_batches_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),approval=str(B/'gedi_batches_approval_20261111/APPROVAL.json'),owners=owners,newly_admitted_area_km2=0,applied_weights=False)
free=shutil.disk_usage(R).free; assert free>=j['min_free_bytes']; save(lp,j)
ret['new_payload_bytes_since_audit']+=charge; ret['current_free_disk_bytes']=free; ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp)); save(rp,ret)
print(json.dumps(summary,indent=2))
