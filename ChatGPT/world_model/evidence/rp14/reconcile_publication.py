"""Retain and charge one post-close sandbox launch refusal without reruns."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os,shutil
D=Path(__file__).resolve().parent;R=D.parents[3];P=D/'publication'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
    old=p.read_bytes() if p.exists() else b'';raw=(json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode()
    if b'\r\n' in old:raw=raw.replace(b'\n',b'\r\n')
    if old.startswith(b'\xef\xbb\xbf'):raw=b'\xef\xbb\xbf'+raw
    tmp=p.with_name(p.name+'.rppub.tmp')
    with tmp.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
lp=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
rp=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j,ret=read(lp),read(rp);before=[sha(lp),sha(rp)]
fp=j['production_focused_plan_20261106'];al=fp['allowance_replacement_20261108'];cl=al['close_20261109']
assert cl['owned_seconds_remaining']==153.36 and cl['new_output_bytes_remaining']==3079176312
assert len(j['owners'])==1087 and not (P/'FAILURE.json').exists()
stamp=datetime.now(timezone.utc).isoformat()
save(P/'FAILURE.json',dict(written_utc=stamp,phase='read-only publication verification after scientific close',
    launch_command='ChatGPT/world_model/.venv/Scripts/python.exe -B ChatGPT/world_model/evidence/rp14/check_test_scope.py',
    exit_code=103,error="did not find executable at Python313/python.exe: Access is denied.",
    cause='Default sandbox denied base interpreter; no test or scientific worker started.',
    resolution='Same read-only identity check passed under the authorized interpreter; no scientific rerun.',
    conservative_processing_charge_seconds=1,terrain_attempts=0,layouts=0))
record=R/'ChatGPT/world_model/REQUESTED_DRAINAGE_PATHS_2026-11-14.md'
docs=[R/x for x in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md')]
backup=P/'before';backup.mkdir()
for p in [lp,rp,record,*docs]:shutil.copy2(p,backup/p.name)
pointer=('**14 November publication reconciliation.** The requested-path repair passes410 local tests with zero skips; no source/test changes followed. '
    'A post-close read-only Python launch was refused by the default sandbox before the check started; the same identity check passed with the authorized interpreter. '
    'Retain and conservatively charge one administrative second. Current processing balance152.36 seconds; attempts16/16 and layouts194/allowance154 remain exhausted, historical40 overrun preserved. '
    'The next one-attempt/one-layout proposal still fits90 seconds and100 MB from existing resources, with no added time/storage. '
    'Accounting: ChatGPT/world_model/evidence/rp14/publication/RECONCILIATION.json.')
for p in docs:
    raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    p.write_bytes(bom+pointer.encode()+nl*2+raw[len(bom):])
base=record.read_bytes()
ip,sp=P/'RETENTION.json',P/'RECONCILIATION.json'
paths={p for p in P.rglob('*') if p.is_file()}|set(docs)|{record,Path(__file__)}
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(paths)]
size=charge=0;capacity=cl['new_output_bytes_remaining']
for _ in range(16):
    record.write_bytes(base+(f'\nPublication reconciliation: one sandbox-refused read-only launch was retained and conservatively charged one second. No test or scientific rerun. '
        f'Current balance: **152.36 seconds and {capacity-charge:,} output bytes**. The original close remains preserved in publication/before.\n\n'
        'Wall-clock: see original close and timestamped publication reconciliation.\n'
        f'Compute and disk consumed: 133.091695200 owned seconds plus1 administrative second; publication adds {charge:,} conservatively inventoried bytes.\n'
        f'Files inventoried in publication reconciliation: {len(entries)+2}.\n'
        'Product value: passing repair and unchanged source evidence are ready for publication; no extra time/storage request.\n').encode())
    row=next(v for v in entries if v['path']==record.relative_to(R).as_posix());row.update(bytes=record.stat().st_size,sha256=sha(record))
    summary=dict(written_utc=stamp,processing_charge_seconds=1,remaining_seconds=152.36,new_payload_bytes=charge,
        remaining_output_bytes=capacity-charge,original_close='ChatGPT/world_model/evidence/rp14/checkpoint/CHECKPOINT.json',
        tests=410,skips=0,source_inputs_unchanged=True,no_scientific_rerun=True,new_attempts=0,new_layouts=0)
    raw=(json.dumps(summary,indent=2)+'\n').encode();payload=sum(v['bytes'] for v in entries)+len(raw)+size
    save(ip,dict(files=entries+[dict(path=sp.relative_to(R).as_posix(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())],inventory_bytes=size,new_payload_bytes=payload))
    actual=ip.stat().st_size
    if size==actual and charge==payload:break
    size=actual;charge=sum(v['bytes'] for v in entries)+len(raw)+actual
else:raise AssertionError('Inventory convergence')
sp.write_bytes(raw);assert charge+read(D/'checkpoint/CHECKPOINT.json')['new_payload_bytes']<100000000
j['unowned_failed_launch_seconds']+=1
j['new_execution_seconds_charged']=j['new_owned_seconds']+j['unowned_failed_launch_seconds']+j.get('non_owner_advisory_seconds_charged',0)
j['new_execution_seconds_remaining']=j['new_owned_seconds_cap']-j['new_execution_seconds_charged']
fp['charged_seconds_this_cycle']+=1;fp['execution_remaining_seconds']=j['new_execution_seconds_remaining']
cl['charged_seconds_receiving_join_cycle']=round(cl['charged_seconds_receiving_join_cycle']+1,2);cl['owned_seconds_remaining']=152.36
al['charged_since_approval_seconds']=round(al['charged_since_approval_seconds']+1,2);al['owned_seconds_remaining_at_record']=round(al['owned_seconds_remaining_at_record']-1,2)
j['new_cycle_payload_bytes']+=charge;j['new_payload_inventories'].append(str(ip));cl['new_output_bytes_this_cycle']+=charge
cl['new_output_bytes_remaining']-=charge;al['new_output_bytes_remaining_at_record']-=charge
j['requested_path_repair_20261114']['publication_reconciliation']=str(sp);j['written_utc']=stamp
assert [sha(lp),sha(rp)]==before;save(lp,j)
ret['new_payload_bytes_since_audit']+=charge;ret.update(written_utc=stamp,current_free_disk_bytes=shutil.disk_usage(R).free)
ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=charge,new_file_count=len(entries)+2,written_utc=stamp,included_in_audit_closing_baseline=False));save(rp,ret)
print(json.dumps(summary,indent=2))
