"""Bounded lstat/scandir-only probe of original166 error paths; no payload opens."""
import collections
import csv
import hashlib
import itertools
import json
import ntpath
import os
from pathlib import Path
import stat
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

SCOPE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/traversalfreeze_r1/out/CEAROI_PHYS_LOG_traversal-error-scope_v1.json')
EXPECTED='0eb660de7c784c86e6a92058f5d696b09721fb68f36fa706e30ab1d44a2d0c79'
CATALOG=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/combined_r1/out/CEAROI_PHYS_LOG_file-inventory_v1.csv')
CAP=1000

def sha(b):return hashlib.sha256(b).hexdigest()
def norm(p):
 p=p.removeprefix('\\\\?\\')
 return ntpath.normcase(ntpath.normpath(p))
def extended(p):
 p=ntpath.abspath(p)
 return '\\\\?\\UNC\\'+p[2:] if p.startswith('\\\\') else '\\\\?\\'+p
def inside(p,root):
 try:return ntpath.commonpath([norm(p),norm(root)])==norm(root)
 except ValueError:return False
def error(exc):
 return dict(exception=type(exc).__name__,message=str(exc),errno=getattr(exc,'errno',None),winerror=getattr(exc,'winerror',None),
  state='ACCESS_DENIED_ORIGIN_UNRESOLVED' if isinstance(exc,PermissionError) or getattr(exc,'winerror',None)==5 else 'MISSING_CURRENT_API' if isinstance(exc,FileNotFoundError) or getattr(exc,'winerror',None) in (2,3) else 'OTHER_ERROR')
def detail(s):
 attr=getattr(s,'st_file_attributes',0)
 return dict(bytes=s.st_size,modified_ns=s.st_mtime_ns,mode=s.st_mode,file_attributes=attr,reparse_tag=getattr(s,'st_reparse_tag',None),
  type='reparse_point' if attr&0x400 else 'directory' if stat.S_ISDIR(s.st_mode) else 'regular_file' if stat.S_ISREG(s.st_mode) else 'other',
  device=s.st_dev,inode=s.st_ino)
def probe(p):
 try:return dict(status='STAT_OK',metadata=detail(os.stat(p,follow_symlinks=False)))
 except OSError as exc:return dict(status='STAT_ERROR',error=error(exc))

def main(a):
 assert declared.record()['declaration']['no_world_region']
 raw=SCOPE.read_bytes();assert sha(raw)==EXPECTED
 scope=json.loads(raw);assert len(scope['records'])==166
 rows=[];supplement=[];targets={};errors=[]
 for r in scope['records']:
  p=r['original_record']['path'];assert inside(p,r['root_path'])
  old=probe(p);ep=extended(p);retry=probe(ep)
  row=dict(**r,normal_probe=old,extended_path=ep,extended_probe=retry,metadata_only=True)
  good=retry if retry['status']=='STAT_OK' else old
  if good['status']!='STAT_OK':
   states={q['error']['state'] for q in (old,retry)}
   row['current_state']='ACCESS_DENIED_ORIGIN_UNRESOLVED' if 'ACCESS_DENIED_ORIGIN_UNRESOLVED' in states else 'MISSING_BOTH_CURRENT_PATH_APIS' if states=={'MISSING_CURRENT_API'} else 'OTHER_ERROR_OR_MIXED'
   row['recursive_debt']='Original path inaccessible; contents not enumerated.'
  elif good['metadata']['type']=='reparse_point':
   row['current_state']='REPARSE_POINT_STAT_ONLY_NOT_FOLLOWED';row['recursive_debt']='Target not followed.'
  elif good['metadata']['type']=='regular_file':
   row['current_state']='FILE_STAT_OK_PAYLOAD_READ_UNTESTED';row['recursive_debt']='No child enumeration applicable; bytes were not opened or hashed.'
  elif good['metadata']['type']=='directory':
   entries=[];listing_path=ep if retry['status']=='STAT_OK' else p
   try:
    with os.scandir(listing_path) as iterator:
     for entry in itertools.islice(iterator,CAP+1):
      if len(entries)==CAP:
       row['listing_capped']=True;break
      ordinary=ntpath.join(p,entry.name);assert inside(ordinary,r['root_path'])
      er=dict(error_index=r['error_index'],parent=p,path=ordinary,root=r['root'],relative_path=ntpath.relpath(ordinary,r['root_path']),entry_name=entry.name)
      try:er.update(status='STAT_OK',metadata=detail(entry.stat(follow_symlinks=False)))
      except OSError as exc:er.update(status='STAT_ERROR',error=error(exc))
      entries.append(er)
    row.setdefault('listing_capped',False);row['current_state']='DIRECTORY_FIRST_LEVEL_CAPPED' if row['listing_capped'] else 'DIRECTORY_FIRST_LEVEL_COMPLETE'
    row['listing_access']='SCANDIR_OK';row['first_level_entries']=len(entries)
    row['recursive_debt']='Child directories not traversed; first-level metadata is not a complete recursive inventory.'
   except OSError as exc:
    row['listing_error']=error(exc);row['current_state']='DIRECTORY_STAT_OK_LIST_ERROR';row['first_level_entries']=len(entries)
    row['recursive_debt']='Listing incomplete; retained entries only.'
   supplement.extend(entries)
  else:row['current_state']='OTHER_TYPE_STAT_ONLY'
  row['normal_failed_extended_succeeded']=old['status']!='STAT_OK' and retry['status']=='STAT_OK'
  targets.setdefault(norm(p),[]).append(('original',r['error_index']))
  rows.append(row)
 for n,e in enumerate(supplement):targets.setdefault(norm(e['path']),[]).append(('entry',n))
 matches={}
 csv.field_size_limit(32*1024*1024)
 with CATALOG.open(encoding='utf-8-sig',newline='') as f:
  for rec in csv.DictReader(f):
   root=next((rr['path'] for rr in scope['roots'] if rr['name']==rec['root']),None)
   if root is None:continue
   p=norm(ntpath.join(root,rec['path']))
   if p in targets:matches.setdefault(p,[]).append(dict(root=rec['root'],path=rec['path'],bytes=rec['bytes'],kind=rec['kind'],sha256_recorded_not_rechecked=rec['sha256']))
 for row in rows:row['original_catalog_exact_path_records']=matches.get(norm(row['original_record']['path']),[])
 for e in supplement:
  e['original_catalog_exact_path_records']=matches.get(norm(e['path']),[]);e['not_in_original_catalog_by_exact_path']=not bool(e['original_catalog_exact_path_records'])
 counts=dict(collections.Counter(r['current_state'] for r in rows))
 first=collections.Counter(e['metadata']['type'] if e['status']=='STAT_OK' else 'STAT_ERROR' for e in supplement)
 new=[e for e in supplement if e['not_in_original_catalog_by_exact_path']]
 result=dict(scope='ORIGINAL166_BOUNDED_AVAILABILITY_RECHECK',scope_path=str(SCOPE),scope_sha256=EXPECTED,original_records=166,
  intentional_exclusions_not_selected=198,records=rows,current_states=counts,normal_failed_extended_succeeded=sum(r['normal_failed_extended_succeeded'] for r in rows),
  first_level_entry_cap_per_error=CAP,first_level_entries=len(supplement),first_level_types=dict(first),
  first_level_entries_absent_original_catalog_by_exact_path=len(new),
  first_level_absent_types=dict(collections.Counter(e['metadata']['type'] if e['status']=='STAT_OK' else 'STAT_ERROR' for e in new)),
  recursive_expansions=0,followed_reparse_points=0,payload_reads=0,payload_hashes=0,semantic_credit=0,canonical_catalog_updates=0,
  denied_origin='A current WinError5 alone cannot distinguish sandbox denial from filesystem ACL. Any such paths remain unresolved pending authorized read-only escalation.',
  errors=errors)
 path=a.out/'CEAROI_PHYS_LOG_traversal-availability_v1.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 entries=a.out/'CEAROI_PHYS_LOG_traversal-first-level-supplement_v1.jsonl'
 with entries.open('w',encoding='utf-8',newline='\n') as f:
  for e in supplement:f.write(json.dumps(e,ensure_ascii=False)+'\n')
 summary={k:v for k,v in result.items() if k!='records'};summary.update(report_sha256=sha(path.read_bytes()),supplement_sha256=sha(entries.read_bytes()))
 (a.out/'CEAROI_PHYS_LOG_traversal-availability-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__':dispatch(main)
