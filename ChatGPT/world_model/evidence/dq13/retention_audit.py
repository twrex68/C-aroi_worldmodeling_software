"""50 GB cadence audit: refresh scoped inventories and preserve active/review evidence."""
import argparse,hashlib,json,shutil,sys,traceback
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root.resolve();D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
state=read(R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json');entries={};inventory_checks=[];outside=[]
def rows(value):
 if isinstance(value,dict):
  if 'path' in value and 'bytes' in value and 'sha256' in value:yield value
  for v in value.values():yield from rows(v)
 elif isinstance(value,list):
  for v in value:yield from rows(v)
for record in state['reconciled_run_records']:
 path=Path(record['inventory']);path=path if path.is_absolute() else R/path
 if not path.is_file():inventory_checks.append(dict(path=str(path),status='MISSING_RETAIN_HISTORY'));continue
 digest=sha(path);inventory_checks.append(dict(path=str(path),status='MATCH' if digest==record.get('sha256') else 'CHANGED_RETAIN_HISTORY',sha256=digest))
 for e in rows(read(path)):
  p=Path(e['path']);p=p if p.is_absolute() else R/p
  if not p.resolve().is_relative_to(R):outside.append(str(p));continue
  entries[str(p)]=dict(e,path=p.relative_to(R).as_posix())
current=[];groups=defaultdict(list);classes=defaultdict(lambda:dict(files=0,current_bytes=0))
for key,e in entries.items():
 p=Path(key);row=dict(e);row['classification']='KEEP ACTIVE' if not ('/evidence/' in e['path'] or '/attestations/' in e['path']) else 'KEEP EVIDENCE'
 if p.is_file() and not p.is_symlink():
  size=p.stat().st_size;row.update(current_bytes=size,status='SIZE_MATCH_HASH_NOT_RECHECKED' if size==e['bytes'] else 'CHANGED_KEEP_CURRENT');classes[row['classification']]['files']+=1;classes[row['classification']]['current_bytes']+=size
  if size==e['bytes'] and 1000000<=size<=16000000:groups[(size,e['sha256'])].append(p)
 else:row.update(current_bytes=0,status='MISSING_OR_LINK_RETAIN_HISTORY')
 current.append(row)
duplicates=[];hash_bytes=0
for (size,digest),paths in sorted(groups.items(),key=lambda x:x[0][0],reverse=True):
 if len(paths)<2 or hash_bytes+size*len(paths)>100000000:continue
 verified=[dict(path=p.relative_to(R).as_posix(),bytes=size,sha256=sha(p)) for p in paths];hash_bytes+=size*len(paths)
 if all(x['sha256']==digest for x in verified):duplicates.append(dict(classification='LOSSLESS CONSOLIDATE',status='OPPORTUNITY_ONLY_REFERENCE_CLOSURE_REQUIRED',files=verified,purpose='Repeated retained evidence payloads; independent receipts must remain usable.',retained_replacement=None,expected_reclaimable_bytes=(len(paths)-1)*size,action='Retain originals until a lossless archive or reference-preserving mapping and readback exists.'))
free=shutil.disk_usage(R).free;assert free>=68719476736
dependencies=[R/'CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md',R/'consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md',R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json']
dependencies.extend(sorted((R/'ChatGPT/world_model/profiles').glob('lp_production_manifest_v6*dependencies*.json')))
out=dict(schema='retention-cadence-audit-v1',written_utc=datetime.now(timezone.utc).isoformat(),completed=True,scope='Prospective since-November-1 scoped inventory payloads, refreshed path sizes and bounded full-hash duplicate opportunities; not a recursive rehash of every historic terrain file.',prior_new_payload_bytes_since_audit=state['new_payload_bytes_since_audit'],current_free_disk_bytes=free,inventory_records=len(inventory_checks),inventory_checks=inventory_checks,unique_inventory_paths=len(current),current_retained_bytes_in_scanned_scope=sum(x['current_bytes'] for x in current),classes=dict(classes),fresh_duplicate_hash_bytes=hash_bytes,consolidation_opportunities=duplicates,expected_reclaimable_bytes=sum(x['expected_reclaimable_bytes'] for x in duplicates),reclaimed_bytes=0,files_deleted=0,files_moved=0,outside_project_inventory_paths=sorted(set(outside)),preserved_dependencies=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in dependencies if p.is_file()],current_round_policy='KEEP ACTIVE native DEM/lineage/masks; KEEP EVIDENCE failed responses, superseded grids and failed verifier diagnostics. No layout saved. Keep unique source evidence and pending qualification inputs.',old_triage_status='Refreshed for this prospective scope only. October move/delete proposals remain historical; filename/size matches do not authorize their execution.',limits=['Inventories are conservative creation accounting, not a claim that all cumulative bytes still exist.','Original deleted ASP smoke-test bytes remain unavailable; original accounting caveat preserved.','No safe discard identified in the reviewed active source/dependency set. Duplicate opportunities need reference-preserving consolidation before deletion.','The close transaction adds this round to the historical baseline and starts the next audit interval; it must preserve this audit and the old total.'])
(a.out/'CURRENT_INVENTORY.json').write_text(json.dumps(current,indent=2)+'\n');out['current_inventory_sha256']=sha(a.out/'CURRENT_INVENTORY.json');(a.out/'AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('completed','inventory_records','unique_inventory_paths','current_retained_bytes_in_scanned_scope','fresh_duplicate_hash_bytes','expected_reclaimable_bytes','reclaimed_bytes','current_free_disk_bytes')}))
