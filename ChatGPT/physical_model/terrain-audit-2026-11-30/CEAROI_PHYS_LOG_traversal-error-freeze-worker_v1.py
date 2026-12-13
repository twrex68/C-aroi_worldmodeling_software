"""Freeze the166 original traversal errors, without probing named targets."""
import collections
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SUMMARY=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/combined_r1/out/CEAROI_PHYS_LOG_inventory-summary_v1.json')
EXPECTED='ac0c5615106e223d7fa2bce80d8511feb02c4ff278bee1a90dd533e972c4081b'

def sha(b):return hashlib.sha256(b).hexdigest()
def inside(path,root):
 try:return ntpath.commonpath([ntpath.normcase(ntpath.abspath(path)),ntpath.normcase(ntpath.abspath(root))])==ntpath.normcase(ntpath.abspath(root))
 except ValueError:return False

def main(a):
 assert declared.record()['declaration']['no_world_region']
 blob=SUMMARY.read_bytes();assert sha(blob)==EXPECTED
 j=json.loads(blob);assert len(j['errors'])==166 and len(j['exclusions'])==198
 roots=j['roots'];records=[]
 for n,old in enumerate(j['errors']):
  owners=[r for r in roots if inside(old['path'],r['path'])];assert len(owners)==1,old
  records.append(dict(error_index=n,original_record=old,root=owners[0]['name'],root_path=owners[0]['path'],
    relative_path=ntpath.relpath(old['path'],owners[0]['path']),path_characters=len(old['path']),
    planned_stat=True,planned_long_path_retry=True,planned_first_level_entry_cap=1000,
    planned_recursive_expansion=False,payload_read_allowed=False,payload_hash_allowed=False))
 result=dict(scope='ORIGINAL166_TRAVERSAL_ERRORS_ONLY',original_summary=str(SUMMARY),original_summary_sha256=EXPECTED,
  original_error_count=166,intentional_exclusions_not_selected=198,records=records,roots=roots,
  original_error_state='All166 original receipts report WinError3 path not found. This is historical API evidence, not proof the files are currently absent.',
  plan=dict(named_paths=166,stat_modes=['original path','Windows extended-length path'],
    first_level_entries_per_directory_maximum=1000,maximum_retained_entries=166000,recursive_expansion=0,
    follow_symlinks_or_junctions=False,payload_reads=0,payload_hashes=0,
    catalog_comparison='Exact normalized paths only against original file inventory, not content identity.'),
  target_probes=0,world_cells_read=0,source_promotions=0,canonical_catalog_updates=0,
  path_length_counts=dict(collections.Counter('over260' if r['path_characters']>260 else 'at_most260' for r in records)))
 path=a.out/'CEAROI_PHYS_LOG_traversal-error-scope_v1.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(selected=len(records),unique_paths=len({r['original_record']['path'] for r in records}),excluded=198,path_length_counts=result['path_length_counts'],scope_sha256=sha(path.read_bytes()))),flush=True)

if __name__=='__main__':dispatch(main)
