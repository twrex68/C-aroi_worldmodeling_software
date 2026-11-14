"""Complete the retained audit inventory after its output reservation was too small."""
import argparse,hashlib,json,shutil,sys,traceback
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root.resolve();D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
state=read(R/'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json');ip=D/'retention_r1/out/CURRENT_INVENTORY.json';items=read(ip);assert isinstance(items,list) and items
classes=defaultdict(lambda:dict(files=0,bytes=0));groups=defaultdict(list);changed=[];seen=set()
for row in items:
 p=R/row['path'];assert p.is_relative_to(R) and p.as_posix() not in seen;seen.add(p.as_posix())
 size=p.stat().st_size if p.is_file() and not p.is_symlink() else 0
 if size!=row['current_bytes']:changed.append(dict(path=row['path'],prior=row['current_bytes'],now=size))
 classes[row['classification']]['files']+=1;classes[row['classification']]['bytes']+=size
 if size==row['bytes'] and 1000000<=size<=16000000:groups[(size,row['sha256'])].append(p)
hashbytes=0;dups=[]
for (size,digest),paths in sorted(groups.items(),reverse=True):
 if len(paths)<2 or hashbytes+size*len(paths)>64000000:continue
 checked=[dict(path=p.relative_to(R).as_posix(),bytes=size,sha256=sha(p)) for p in paths];hashbytes+=size*len(paths)
 if all(x['sha256']==digest for x in checked):dups.append(dict(classification='LOSSLESS CONSOLIDATE',status='OPPORTUNITY_ONLY_KEEP_ORIGINALS',files=checked,expected_reclaimable_bytes=(len(paths)-1)*size,purpose='Repeated evidence payloads with live provenance paths; preserve distinct receipts.',replacement=None,dependencies='No deletion before a reference-preserving archive/catalog mapping and full readback exist.'))
checks=[]
for rec in state['reconciled_run_records']:
 p=Path(rec['inventory']);p=p if p.is_absolute() else R/p
 checks.append(dict(path=str(p),status='MATCH' if p.is_file() and sha(p)==rec.get('sha256') else 'MISSING_OR_CHANGED_KEEP_HISTORY'))
deps=[R/'CEAROI_DISK_RETENTION_TRIAGE_2026-10-03.md',R/'consulting - claude/proposed_prompts/CEAROI_OPERATING_LAW.md',R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json']+list((R/'ChatGPT/world_model/profiles').glob('lp_production_manifest_v6*dependencies*.json'))
free=shutil.disk_usage(R).free;assert free>68719476736
out=dict(schema='retention-cadence-audit-v1',completed=True,written_utc=datetime.now(timezone.utc).isoformat(),scope='Fresh size review of prospective scoped inventory paths; bounded full-hash duplicate opportunities; not an entire-project content rehash.',prior_new_payload_bytes_since_audit=state['new_payload_bytes_since_audit'],current_inventory_path=ip.relative_to(R).as_posix(),current_inventory_sha256=sha(ip),unique_inventory_paths=len(items),current_retained_bytes_in_scanned_scope=sum(x['bytes'] for x in classes.values()),classes=dict(classes),changed_since_inventory=changed,inventory_checks=checks,fresh_duplicate_hash_bytes=hashbytes,consolidation_opportunities=dups,expected_reclaimable_bytes=sum(x['expected_reclaimable_bytes'] for x in dups),reclaimed_bytes=0,files_deleted=0,files_moved=0,current_free_disk_bytes=free,preserved_dependencies=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in deps if p.is_file()],current_round_policy='KEEP ACTIVE native source pixels, lineage and current screening grids. KEEP EVIDENCE failed HTTP payloads, superseded grids, failed checks and audit inventory.',old_triage_status='October triage refreshed for this prospective scope only; its old move/delete proposals were not executed. Matched names/sizes are not deletion evidence.',limits=['No safe discard identified in reviewed active evidence. Verified duplicates remain until retained references and archive readback are secured.','Current retained bytes cover explicit scoped inventories; external/WSL installations and unlisted files are not claimed as measured here.','Deleted original ASP smoke-test bytes remain unknown; cumulative conservative accounting caveat persists.','The first audit worker wrote a complete 17.9 MB inventory but exceeded its 12 MB job output reservation. This successor verifies/reuses it; both owners and all bytes are charged.','Audit baseline is reset only by the closing transaction after this report is verified; no allowance is added.'])
(a.out/'AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('completed','unique_inventory_paths','current_retained_bytes_in_scanned_scope','fresh_duplicate_hash_bytes','expected_reclaimable_bytes','reclaimed_bytes','current_free_disk_bytes')}))
