"""Close the paired diagnostic with the preceding GEDI checkpoint recipe.

REUSE CHECK: close_gedi_batches_20261111 provides owner accounting, snapshots,
atomic publication and converged byte inventory. R2 closes this next evidence
block without repeating the already charged external source downloads.
"""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil
R=Path(__file__).resolve().parents[4]; E=R/'ChatGPT/world_model/evidence'; B=E/'LP_R04_20261025'; S=R/'v3_new_world/modeling/scripts/_scratch'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def publish(p,raw):
    tmp=p.with_name(p.name+'.pair-close.tmp')
    with tmp.open('xb') as f:f.write(raw); f.flush(); os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):
    old=p.read_bytes() if p.exists() else b''; text=json.dumps(v,indent=2,ensure_ascii=False)+'\n'
    if b'\r\n' in old:text=text.replace('\n','\r\n')
    publish(p,(b'\xef\xbb\xbf' if old.startswith(b'\xef\xbb\xbf') else b'')+text.encode())
lp=B/'repair25_approved_cycle_20261101.json'; rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'; j,ret=read(lp),read(rp)
fp=j['production_focused_plan_20261106']; al=fp['allowance_replacement_20261108']; cl=al['close_20261109']
assert len(j['owners'])==686 and cl['owned_seconds_remaining']==54.48 and cl['new_output_bytes_remaining']==184515074
proof=read(B/'gedi_usgs_verify_20261111/out/REPORT.json'); audit=read(B/'gedi_production_gate_audit_20261111/out/REPORT.json')
assert proof['passed'] and sum(r['paired_shots'] for r in proof['results'])==7773
assert audit['manifest_valid'] and audit['local_assets_verified'] and not audit['production_ready']
names=['gedi_usgs_pairing_20261111','gedi_usgs_verify_20261111','gedi_production_gate_audit_20261111']; owners=[]
for name in names:
    p=E/(name+'_owner.result.json'); v=read(p); assert v['state']=='WORKER_EXITED' and v['accounting']['active_processes']==0
    assert not any(x['result']==str(p) for x in j['owners'])
    owners.append(dict(result=str(p),seconds=v['elapsed_seconds'],state=v['state'],active_processes=0,peak_memory_bytes=v['accounting']['reported_peak_job_memory_bytes']))
used=sum(v['seconds'] for v in owners); remaining=round(54.48-used,2); assert remaining>0
O=B/'gedi_usgs_checkpoint_20261111'; O.mkdir(); stamp=datetime.now(timezone.utc).isoformat()
first=min(datetime.fromisoformat(read(E/(n+'_owner.start.json'))['written_utc']) for n in names); wall=(datetime.fromisoformat(stamp)-first).total_seconds()
docs=['AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md','ChatGPT/world_model/LP_EARTH_SEEDED_REPAIR_PLAN_2026-10-31.md']
for i,p in enumerate([lp,rp,R/'README.md']+[R/d for d in docs]):shutil.copy2(p,O/f'before_{i}_{p.name}')
pointer=('**11 November - GEDI paired with accepted USGS support; datum hold explicit.** Georgia retains 2,991 land-screened pairs on five orbits, one reserved; Nebraska 4,782 on seven orbits, two reserved. '
    'WorldCover identifies substantial Nebraska cropland/grassland support. Independent source/mask/cover sampling passes; no non-ballpark local vertical conversion is available. '
    'Cross-datum differences are diagnostic only; no offsets or weights applied. The pinned manifest verifies 108 identities but is not production ready. '
    'A1 remains 7,254.796875 km2, short by 519.203125 km2. Existing Spanish masks and the separate 240-second full-suite request remain pending; no broad GEDI acquisition is required for the next plate step. '
    f'All three owners are closed; {remaining:.2f} owned seconds remain, layouts 112/112, attempts 7/14. '
    'Record and direct test-plate route: ChatGPT/world_model/GEDI_USGS_PAIRING_2026-11-11.md. No source admission, composition or fitting.')
for rel in docs:
    p=R/rel; raw=p.read_bytes(); bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b''
    publish(p,bom+pointer.encode()+b'\n\n'+raw[len(bom):])
p=R/'README.md'; raw=p.read_bytes(); anchor=b'The [Georgia and Nebraska GEDI intake]'; pos=raw.index(anchor)
extra=('The [USGS pairing check](ChatGPT/world_model/GEDI_USGS_PAIRING_2026-11-11.md) retains 2,991 Georgia and 4,782 Nebraska observations within accepted source support and mapped land. '
    'Nebraska adds cropland and grassland calibration coverage. Vertical-datum conversion and independent validation remain unresolved; these diagnostics do not add donor area or block use of the already accepted DTM sources. '
    'The next test-plate gates remain Spanish mask confirmation, the measured source-area shortfall, complete local tests, and explicit whole-unit 50 m profile integration.\n\n').encode()
publish(p,raw[:pos]+extra+raw[pos:])
record=R/'ChatGPT/world_model/GEDI_USGS_PAIRING_2026-11-11.md'; body=record.read_bytes()
files={record,Path(__file__)}|{R/d for d in docs+['README.md']}
for name in names:files.update((B/name).rglob('*')); files.update(E.glob(name+'_owner.*'))
files.update(O.rglob('*'))
for name in ['gedi_residual_20261111_r2.py','verify_gedi_pairing_20261111_r2.py','production_checkpoint_audit_20261111.py']:files.add(S/name)
entries=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files) if p.is_file()]
ip=O/'RETENTION.json'; sp=O/'CHECKPOINT.json'; size=charge=0
summary=dict(written_utc=stamp,owners_charged=3,owned_seconds=used,remaining_seconds=remaining,paired_shots=dict(georgia=2991,nebraska=4782),independent_readback_passed=True,datum_qualified=False,applied_weights=False,production_manifest_valid=True,local_identities_verified=108,production_ready=False,full_suite_rerun=False,newly_admitted_area_km2=0,layouts_used=0,terrain_attempts_used=0)
for _ in range(16):
    tail=(f'\nWall-clock spent: {wall:.2f} seconds from first owner to evidence close; preparation and later Git work excluded.\n'
        f'Compute and disk consumed: {used:.6f} owned seconds; {charge:,} new bytes. Remaining: {remaining:.2f} seconds and {184515074-charge:,} output bytes.\n'
        f'Files added/accounted: {len(entries)+2} paths or versions; zero layouts, zero terrain attempts, no original GEDI or terrain copies.\n'
        'Product value: independently verified crop/grass/forest calibration support and an explicit source-area/test/integration route to the 50 m test plate, without applying unqualified height corrections.\n')
    publish(record,body+tail.encode()); ent=next(x for x in entries if x['path']==str(record)); ent.update(bytes=record.stat().st_size,sha256=sha(record))
    summary.update(new_bytes=charge,remaining_bytes=184515074-charge,retention_bytes_since_audit=ret['new_payload_bytes_since_audit']+charge)
    sr=(json.dumps(summary,indent=2)+'\n').encode(); se=dict(path=str(sp),bytes=len(sr),sha256=hashlib.sha256(sr).hexdigest()); total=sum(v['bytes'] for v in entries)+len(sr)+size
    inventory=dict(written_utc=stamp,kind='gedi-usgs-pairing',files=entries+[se],inventory_bytes=size,new_payload_bytes=total,inventoried_path_count=len(entries)+2,active_owners_uncharged=[],external_downloads_recharged=False)
    save(ip,inventory); actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual; charge=sum(v['bytes'] for v in entries)+len(sr)+actual
else:raise AssertionError('Inventory did not stabilize')
publish(sp,sr); assert 0<charge<184515074
j['owners'].extend(owners); j['new_owned_seconds']+=used; j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']; j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=used; fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']; cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+used,2); cl['owned_seconds_remaining']=remaining
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+used,2); al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-used,2)
j['new_cycle_payload_bytes']+=charge; j['new_payload_inventories'].append(str(ip)); cl['new_output_bytes_this_cycle']+=charge; cl['new_output_bytes_remaining']-=charge; al['new_output_bytes_remaining_at_record']-=charge
j['status']='GEDI_USGS_PAIRED_DATUM_HOLD_AND_PRODUCTION_GATE_AUDIT'; j['written_utc']=stamp; j['gedi_usgs_checkpoint_20261111']=dict(inventory=str(ip),summary=str(sp),owners=owners,newly_admitted_area_km2=0,applied_weights=False)
free=shutil.disk_usage(R).free; assert free>=j['min_free_bytes']; save(lp,j)
ret['new_payload_bytes_since_audit']+=charge; ret['current_free_disk_bytes']=free; ret['written_utc']=stamp; ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp)); save(rp,ret)
print(json.dumps(summary,indent=2))
