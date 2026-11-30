"""Summarize already probed path metadata only. No target stat/list/read/hash."""
import collections
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/traversalprobe_r1/out')
REPORT=BASE/'CEAROI_PHYS_LOG_traversal-availability_v1.json'
ENTRIES=BASE/'CEAROI_PHYS_LOG_traversal-first-level-supplement_v1.jsonl'
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(p):return ntpath.normcase(ntpath.normpath(p))

def main(a):
 assert declared.record()['declaration']['no_world_region']
 rb=REPORT.read_bytes();eb=ENTRIES.read_bytes()
 assert sha(rb)=='e7fac86f79c48d221865b54a4bc10163fa2aa2d6b259bf52769948b96527ac51'
 assert sha(eb)=='d3e05f89dfbb252fe1ca2fa1c981c4988845bc05e2039da334161e2479b1b9fa'
 j=json.loads(rb);entries=[json.loads(x) for x in eb.splitlines()];files=[]
 for r in j['records']:
  assert r['normal_probe']['status']=='STAT_ERROR' and r['normal_probe']['error']['winerror']==3
  assert r['extended_probe']['status']=='STAT_OK'
  if r['extended_probe']['metadata']['type']!='regular_file':continue
  files.append(dict(origin='ORIGINAL_NAMED_ERROR_FILE',error_index=r['error_index'],path=r['original_record']['path'],root=r['root'],
   relative_path=r['relative_path'],extended_path=r['extended_path'],metadata=r['extended_probe']['metadata'],
   original_catalog_exact_path_records=r['original_catalog_exact_path_records'],payload_read_access='UNTESTED_NO_PAYLOAD_OPEN',
   content_identity='UNHASHED_NOT_DEDUPLICATED_BY_CONTENT',semantic_review='NOT_READ'))
 for e in entries:
  assert e['status']=='STAT_OK' and e['metadata']['type']=='regular_file'
  files.append(dict(origin='FIRST_LEVEL_ERROR_DIRECTORY_CHILD',error_index=e['error_index'],path=e['path'],root=e['root'],relative_path=e['relative_path'],
    extended_path='\\\\?\\'+ntpath.abspath(e['path']),metadata=e['metadata'],original_catalog_exact_path_records=e['original_catalog_exact_path_records'],
    payload_read_access='UNTESTED_NO_PAYLOAD_OPEN',content_identity='UNHASHED_NOT_DEDUPLICATED_BY_CONTENT',semantic_review='NOT_READ'))
 unique={}
 for f in files:
  key=norm(f['path']);assert key not in unique,('unexpected path overlap',key)
  unique[key]=f
 assert len(files)==169 and all(not f['original_catalog_exact_path_records'] for f in files)
 extensions={}
 for f in files:
  ext=ntpath.splitext(f['path'])[1].lower()
  d=extensions.setdefault(ext,dict(paths=0,bytes=0));d['paths']+=1;d['bytes']+=f['metadata']['bytes']
 groups=collections.Counter()
 for f in files:
  ext=ntpath.splitext(f['path'])[1].lower()
  role='source_extension_unread' if ext=='.py' else 'document_extension_unread' if ext=='.md' else 'numba_cache_extension_unread' if ext in ('.nbi','.nbc') else 'metadata_extension_unread' if ext in ('.json','.xml') else 'image_extension_undecoded' if ext=='.jpg' else 'unclassified_extension'
  f['extension_role_metadata_only']=role;groups[role]+=1
 result=dict(scope='NONCANONICAL_METADATA_ONLY_AVAILABILITY_SUPPLEMENT',original_errors=166,original_named_regular_files=165,original_named_directories=1,
  first_level_additional_files=4,total_unique_file_paths=169,total_stat_bytes=sum(f['metadata']['bytes'] for f in files),
  original_named_file_paths_present_original_catalog=0,original_named_file_paths_absent_original_catalog=165,
  child_file_paths_present_original_catalog=0,child_file_paths_absent_original_catalog=4,
  state_counts=j['current_states'],all166_extended_stat_ok=True,all166_normal_stat_winerror3=True,
  current_access_denied=0,current_missing_after_extended_retry=0,current_other_stat_errors=0,
  directory_lists_complete=1,directory_lists_capped=0,unlisted_child_directories=0,recursive_expansion=0,
  extension_metadata=extensions,extension_role_counts_metadata_only=dict(groups),records=files,
  original_report=str(REPORT),original_report_sha256=sha(rb),first_level_report=str(ENTRIES),first_level_report_sha256=sha(eb),
  source_scope=j['scope_path'],source_scope_sha256=j['scope_sha256'],
  limitations=['Stat/list access only; file payload read permission and hash identity remain untested.',
   '169 unique paths are not169 unique contents; same name/byte size does not establish duplicate hashes.',
   'No source, document, image, cache or scientific payload was read.',
   'The original inventory and its counts remain unchanged; this is an explicit finite supplement awaiting root review.',
   'This resolves the named original166 API failure locations only, not arbitrary excluded paths or global availability.'],
  target_probes_this_job=0,payload_reads=0,payload_hashes=0,world_cells_read=0,semantic_credit=0,canonical_catalog_updates=0)
 dest=a.out/'CEAROI_PHYS_LOG_traversal-metadata-supplement_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 summary={k:v for k,v in result.items() if k!='records'};summary['supplement_sha256']=sha(dest.read_bytes())
 (a.out/'CEAROI_PHYS_LOG_traversal-final-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__':dispatch(main)
