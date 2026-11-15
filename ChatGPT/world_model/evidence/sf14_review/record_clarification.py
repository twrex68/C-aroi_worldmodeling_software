"""Append a scope clarification after closure; preserve all closed run evidence."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,os
D=Path(__file__).resolve().parent;R=D.parents[3]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,b):
    tmp=p.with_name(p.name+'.sfclarify.tmp')
    with tmp.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
    os.replace(tmp,p)
def save(p,v):write(p,(json.dumps(v,indent=2)+'\n').encode())
ledgerpath=R/'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json';retpath=R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
ledger,retention=read(ledgerpath),read(retpath);before=[sha(ledgerpath),sha(retpath)]
allowance=ledger['production_focused_plan_20261106']['allowance_replacement_20261108'];balance=allowance['close_20261109']
assert balance['new_output_bytes_remaining']==376334925 and len(ledger['owners'])==1189
assert not (D/'CLARIFICATION.json').exists()
text=('Review clarification: the segment and local corridor are conservative subsets of jointly feasible initialization/carving pairs. Their unchanged result does not rule out coordinated improvements outside the tested corridor, potentially even with the retained drainage trees. Joint path selection is the next proposed investigation, not a proved necessity. Original references, controls, limits, ranges, results and adoption holds are unchanged.')
files=[]
for rel in ('AGENTS.md','AUTHOR_DECISION_QUEUE.md','CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_LP_PRODUCTION_HANDOFF_2026-11-09.md'):
    p=R/rel;raw=p.read_bytes();bom=b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'';nl=b'\r\n' if b'\r\n' in raw else b'\n'
    write(p,bom+('**14 November shared-feasibility review clarification.** '+text).encode()+nl*2+raw[len(bom):]);files.append(p)
p=R/'README.md';raw=p.read_bytes();old=b'The next repair must choose initialization and carving paths together; keeping the old trees or tuning another blend has not repaired morphology.'
new=b'The next proposed test chooses initialization and carving paths together. The tested conservative corridor did not repair morphology; coordinated improvements outside it, even with retained trees, are not ruled out.'
assert raw.count(old)==1;write(p,raw.replace(old,new,1));files.append(p)
p=R/'ChatGPT/world_model/SHARED_DRAINAGE_FEASIBILITY_2026-11-14.md'
write(p,p.read_bytes()+('\n## Post-close review clarification\n\n'+text+'\n\nThis append supersedes any implication above that joint topology changes were proved necessary. The closed experiment and its original inventory remain unchanged historical evidence. This documentation-only follow-up has no numerical job or new test claim.\n').encode());files.append(p)
stamp=datetime.now(timezone.utc).isoformat()
save(D/'CLARIFICATION.json',dict(written_utc=stamp,clarification=text,reviewer_tool_calls=0,numerical_execution=False,production_changes=False,
    parent_checkpoint='ChatGPT/world_model/evidence/sf14/checkpoint/CHECKPOINT.json',parent_checkpoint_sha256=sha(R/'ChatGPT/world_model/evidence/sf14/checkpoint/CHECKPOINT.json'),
    ledger_before_sha256=before[0],retention_before_sha256=before[1],prior_remaining_bytes=376334925,processing_seconds_charged=0,prior_test_seconds_charged=31.238239299986162))
files += [D/'CLARIFICATION.json',Path(__file__)]
entries=[dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p)) for p in files]
size=0;inventory=D/'RETENTION.json'
for _ in range(16):
    charge=sum(v['bytes'] for v in entries)+size
    data=dict(written_utc=stamp,files=entries,inventory_bytes=size,new_payload_bytes=charge,remaining_output_bytes=376334925-charge,active_owners_uncharged=[])
    raw=(json.dumps(data,indent=2)+'\n').encode()
    if len(raw)==size:break
    size=len(raw)
else:raise AssertionError('Inventory did not stabilize')
write(inventory,raw)
assert [sha(ledgerpath),sha(retpath)]==before
ledger['new_cycle_payload_bytes']+=charge;ledger['new_payload_inventories'].append(str(inventory))
balance['new_output_bytes_this_cycle']+=charge;balance['new_output_bytes_remaining']-=charge;allowance['new_output_bytes_remaining_at_record']-=charge
ledger['shared_stage_feasibility_review_clarification_20261114']=dict(record=str(D/'CLARIFICATION.json'),inventory=str(inventory),scope_only=True)
ledger['written_utc']=stamp;save(ledgerpath,ledger)
retention['new_payload_bytes_since_audit']+=charge;retention['written_utc']=stamp
retention['reconciled_run_records'].append(dict(inventory=str(inventory),sha256=sha(inventory),new_payload_bytes=charge,new_file_count=len(entries)+1,written_utc=stamp,included_in_audit_closing_baseline=False))
save(retpath,retention)
print(json.dumps(dict(documentation_bytes_charged=charge,total_round_and_followup_bytes=64270478+charge,remaining_bytes=376334925-charge,processing_seconds=31.238239299986162)))
