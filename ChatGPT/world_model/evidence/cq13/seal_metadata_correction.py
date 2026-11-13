"""Preserve and clarify one inherited report field; no numerical arrays change."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];O=D/'metadata_correction'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.cq13meta.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
assert not O.exists();O.mkdir()
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json';before=[sha(lp),sha(rp)]
j,ret=read(lp),read(rp);al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==559 and len(j['owners'])==952
old=D/'masks_final_r1/out/REPORT.json';new=old.with_name('REPORT_v2.json');assert not new.exists()
r=read(old);assert r['changed_from_prior_role_cells']==18877
r['preparation_changed_from_prior_role_cells']=r.pop('changed_from_prior_role_cells')
r['metadata_correction']='The inherited 18,877-cell difference belongs to preparation r2 before proper-name corrections. It is not the final mask difference and is now explicitly named as preparation metadata. All final role counts, arrays, qualification holds and verified values are unchanged.'
r['supersedes_report_sha256']=sha(old);save(new,r)
record=R/'ChatGPT/world_model/CANTERBURY_SOURCE_QUALIFICATION_2026-11-13.md';shutil.copy2(record,O/'record_before.md')
s=record.read_text(encoding='utf-8');s=s.replace('(evidence/cq13/masks_final_r1/out/REPORT.json)','(evidence/cq13/masks_final_r1/out/REPORT_v2.json)')
s+='\n## Metadata review correction\n\nThe final report v2 explicitly labels its inherited 18,877-cell change count as preparation-stage metadata; it is not the final role difference after correcting proper names. The original report is retained. All final per-role areas, saved arrays, independent checks and the inspected plate are unchanged. No numerical rerun or replacement layout is required. Supplementary payload accounting is in `evidence/cq13/metadata_correction/CHECKPOINT.json`.\n'
record.write_text(s,encoding='utf-8')
stamp=datetime.now(timezone.utc).isoformat();paths=[Path(__file__),new,record,O/'record_before.md']
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
capacity=cl['new_output_bytes_remaining'];ip=O/'RETENTION.json';sp=O/'CHECKPOINT.json';charge=size=0
summary=dict(written_utc=stamp,administrative_metadata_only=True,owned_seconds_charged=0,remaining_seconds=559,
    numeric_arrays_unchanged=True,layout_unchanged=True,new_layouts=0,new_terrain_attempts=0,
    original_report_sha256=sha(old),corrected_report_sha256=sha(new))
for _ in range(12):
    summary.update(new_payload_bytes=charge,remaining_output_bytes=capacity-charge)
    raw=(json.dumps(summary,indent=2)+'\n').encode();total=sum(x['bytes'] for x in entries)+len(raw)+size
    save(ip,dict(files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=total))
    actual=ip.stat().st_size
    if actual==size and total==charge:break
    size=actual;charge=sum(x['bytes'] for x in entries)+len(raw)+size
else:raise AssertionError('Inventory did not stabilize')
sp.write_bytes(raw)
assert charge<100000 and read(D/'checkpoint/CHECKPOINT.json')['new_payload_bytes']+charge<100000000
assert [sha(lp),sha(rp)]==before
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip))
cl['new_output_bytes_this_cycle']+=charge;cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['canterbury_source_qualification_20261113']['metadata_correction']=str(sp);j['written_utc']=stamp;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret['written_utc']=stamp
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp));save(rp,ret)
print(json.dumps(summary,indent=2))
