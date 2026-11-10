"""Reconcile the allowance, owners list and retention accounting (audit TA-014).
REUSE CHECK: the 9 Nov recurring audit's receipt census
(terrain_progress_audit_20261109/resource_reconciliation.json) and the close
conventions of close_pool_hierarchy_20261109. Appends the 19 omitted owner
receipts WITHOUT re-charging their already-charged seconds, declares the
replacement allowance clock authoritative, inventories the two payload
batches missing from retention reconciliation, and aligns the drainage
disposition wording with the audit's connected-evidence critique. Bookkeeping
only: no terrain, no attempt, no owned execution.
"""
from pathlib import Path
import json,hashlib,datetime,shutil
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';evd=root/'ChatGPT/world_model/evidence'
out=ev/'allowance_reconciliation_20261109';out.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):Path(p).write_text(json.dumps(j,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
lp=ev/'repair25_approved_cycle_20261101.json';rp=root/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
j=read(lp);ret=read(rp)
assert j['candidate_attempts_used']==7 and len(j['owners'])==310 and j['status']=='UNIT1_POOL_HIERARCHY_COMPLETE_CONTINUATION_OPEN'
shutil.copy2(lp,out/'before_reconciliation_ledger.json');shutil.copy2(rp,out/'before_reconciliation_retention.json')
audit=read(root/'ChatGPT/terrain_progress_audit_20261109/resource_reconciliation.json')
omitted=audit['post_approval_omitted_from_old_owner_list'];assert len(omitted)==19
have={str(Path(x['result']).resolve()) for x in j['owners']}
rows=[];omsec=0.
for o in omitted:
 p=(root/o['path']).resolve();r=read(p)
 assert r['accounting']['active_processes']==0 and str(p) not in have
 assert abs(r['elapsed_seconds']-o['seconds'])<1e-6
 rows.append(dict(result=str(p),seconds=r['elapsed_seconds'],state=r['state'],active_processes=0,peak_memory_bytes=r['accounting']['reported_peak_job_memory_bytes'],reconciled_20261109=True,seconds_previously_charged=True))
 omsec+=r['elapsed_seconds']
assert abs(omsec-722.974294899981)<1e-6
j['owners'].extend(rows)
# Clock declaration: the replacement allowance close record governs launches;
# the top-level counter is a legacy cumulative-cycle figure.
al=j['production_focused_plan_20261106']['allowance_replacement_20261108'];cl=al['close_20261109']
receipt_remaining=28800.0-(audit['post_approval_seconds']+2006.4341933000005)
assert abs(receipt_remaining-cl['owned_seconds_remaining'])<0.02,(receipt_remaining,cl['owned_seconds_remaining'])
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
j['allowance_reconciliation_20261109']=dict(
 authoritative_clock='production_focused_plan_20261106.allowance_replacement_20261108.close_20261109.owned_seconds_remaining',
 receipt_derived_remaining_seconds=round(receipt_remaining,3),
 ledger_remaining_seconds=cl['owned_seconds_remaining'],
 omitted_receipts_appended=19,omitted_receipt_seconds=round(omsec,3),
 omitted_seconds_already_charged='The 16 receiving-join and 3 swap-null receipt seconds were charged in the 8-9 Nov close records (235.519 + 487.455 s); appending the rows adds bookkeeping identity only, no new charge.',
 legacy_top_level_clock='new_execution_seconds_remaining is a cumulative-cycle counter that predates the replacement allowance and must not govern launches.',
 source='ChatGPT/terrain_progress_audit_20261109/resource_reconciliation.json (independent receipt census)',written_utc=now)
j['new_execution_seconds_note']='Legacy cumulative-cycle counter; launch decisions use allowance_replacement_20261108.close_20261109 (see allowance_reconciliation_20261109).'
# Retention: inventory the two reported-but-unreconciled payload batches.
prior=set()
for path in j['new_payload_inventories']:
 if Path(path).is_file():prior.update(str(Path(x['path']).resolve()) for x in read(path).get('files',[]))
def batch(name,roots,extras):
 files=set()
 for d in roots:
  d=Path(d)
  if d.is_dir():files.update(q for q in d.rglob('*') if q.is_file())
 for e in extras:
  e=Path(e)
  if e.is_file():files.add(e)
 skipped=[str(p) for p in sorted(files) if str(p.resolve()) in prior]
 files={p for p in files if str(p.resolve()) not in prior}
 frows=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(files)]
 payload=sum(x['bytes'] for x in frows)
 inv=dict(schema='scoped-new-payload-inventory-v1',written_utc=now,batch=name,files=frows,payload_bytes_excluding_inventory=payload,inventory_bytes=0,new_payload_bytes=payload,new_file_count=len(frows)+1,already_inventoried_skipped=skipped,excluded='Reconciliation inventory for a batch reported in owner/close records but absent from retention reconciliation (audit TA-014); replacement byte clock already carries these bytes, so no byte-clock change here.')
 ip=out/('RETENTION_%s.json'%name)
 for _ in range(8):
  save(ip,inv);size=ip.stat().st_size
  if size==inv['inventory_bytes']:break
  inv['inventory_bytes']=size;inv['new_payload_bytes']=payload+size
 assert ip.stat().st_size==inv['inventory_bytes']
 prior.update(str(Path(x['path']).resolve()) for x in frows)
 return ip,inv
swap_roots=[evd/'swap_null_proofs_20261108']
swap_extras=[]
for stem in ('seam_v13_to_v15','interiors_v13_to_v14','integrity_v8_to_v14'):
 sp=evd/'swap_null_proofs_20261108'/(stem+'_owner.start.json')
 if sp.is_file():
  st=read(sp)
  for key in ('work','out'):
   if Path(st[key]).is_dir():swap_roots.append(st[key])
join_roots=sorted(d for d in ev.iterdir() if d.is_dir() and d.name.startswith(('receiving_join_','_w_rj','_owner_rj')))
join_extras=sorted(q for q in evd.iterdir() if q.is_file() and q.name.startswith('receiving_join_'))
ip1,inv1=batch('swap_null_proofs_20261108',swap_roots,swap_extras)
ip2,inv2=batch('receiving_join_20261108',join_roots,join_extras)
for ip,inv in ((ip1,inv1),(ip2,inv2)):
 j['new_payload_inventories'].append(str(ip))
 ret['new_payload_bytes_since_audit']+=inv['new_payload_bytes']
 ret['reconciled_run_records'].append(dict(inventory=str(ip),sha256=sha(ip),new_payload_bytes=inv['new_payload_bytes'],new_file_count=inv['new_file_count'],written_utc=now,reconciliation=True))
# Disposition wording aligned with the audit's connected-evidence critique.
rj=j['production_focused_plan_20261106']['connected_adaptation']['receiving_correction']['receiving_join_20261108']
rj['drainage_disposition_audit_alignment_20261109']='Per the 9 Nov recurring audit (TA-015): the 9 Nov per-pool statements are local model interpretations under declared approximations, not a connected-network proof. Earlier wording that the raw terminals are "not fitting defects" was stronger than the evidence permits; whether any depression is an undesirable fitting artifact stays open until source-versus-assembly-versus-fit attribution is done. Connected closure requires cascade propagation of per-component outflow, external-inflow obligations and boundary accounting on the fixed r5 surface; see the cascade disposition evidence once recorded.'
j['written_utc']=now
save(lp,j)
free=shutil.disk_usage(root).free;assert free>=j['min_free_bytes']
ret['current_free_disk_bytes']=free;ret['written_utc']=now
save(rp,ret)
summary=dict(owners=len(j['owners']),omitted_appended=19,omitted_seconds_already_charged=round(omsec,3),authoritative_remaining_seconds=cl['owned_seconds_remaining'],receipt_derived_remaining_seconds=round(receipt_remaining,3),swap_batch_bytes=inv1['new_payload_bytes'],join_batch_bytes=inv2['new_payload_bytes'],retention_since_audit_bytes=ret['new_payload_bytes_since_audit'],free_disk_bytes=free)
save(out/'RECONCILIATION.json',dict(status='TA014_ALLOWANCE_RETENTION_RECONCILED',summary=summary,note='Bookkeeping reconciliation only; no charge, attempt, layout or terrain change. The replacement byte clock already carried both batches; retention reconciliation and the owners list now agree with the receipt census.'))
print(json.dumps(summary,indent=2))
