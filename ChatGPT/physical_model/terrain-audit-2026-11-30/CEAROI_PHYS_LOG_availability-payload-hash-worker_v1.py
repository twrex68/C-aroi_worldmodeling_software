"""Hash only fixed169 availability files; no cache import/unpickle or image decode."""
import collections
import csv
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

A=Path(__file__).parent
SCOPE=A/'CEAROI_PHYS_LOG_traversal-metadata-supplement_v1.json'
EXPECTED='a037b69cc33044328afe35ccfd1dea72d54cfaf2b0783effdfac237008e31f9e'
def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 blob=SCOPE.read_bytes();assert sha(blob)==EXPECTED
 j=json.loads(blob);assert len(j['records'])==169 and j['total_stat_bytes']==5660891
 policy=json.loads((A/'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8-sig'))
 shared=A/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
 with shared.open(encoding='utf-8-sig',newline='') as f:team=list(csv.DictReader(f))
 full={r['sha256']:r for r in team if r['semantic_review'] in policy['full_body_aliases']}
 rows=[];errors=[];groups={}
 for r in j['records']:
  p=Path(r['extended_path']);ext=ntpath.splitext(r['path'])[1].lower()
  try:
   before=p.stat();raw=p.read_bytes();after=p.stat()
   assert len(raw)==r['metadata']['bytes']==before.st_size==after.st_size,(str(p),'LENGTH_CHANGED')
   assert before.st_mtime_ns==after.st_mtime_ns==r['metadata']['modified_ns'],(str(p),'MODIFIED_CHANGED')
  except (OSError,AssertionError) as exc:errors.append(dict(path=r['path'],error=repr(exc)));continue
  h=sha(raw);row=dict(r,sha256=h,hash_bytes=len(raw),extension=ext,raw_hash_method='SHA256_OVER_EXACT_EXTENDED_LENGTH_PATH_BYTES',
   observed_modified_ns=after.st_mtime_ns,semantic_review='UNREAD_HASH_ONLY')
  if ext in ('.py','.md','.json','.xml'):
   retained=a.out/('CEAROI_PHYS_LOG_availability-original-'+h+'_v1'+ext)
   if not retained.exists():retained.write_bytes(raw)
   row['source_capture_path']=str(retained)
  if ext in ('.nbc','.nbi'):
   row['nonexecuting_prefix_hex']=raw[:16].hex();row['prefix_length']=min(16,len(raw))
   row['header_description']='PICKLE_PROTOCOL_PREFIX_ONLY_NO_UNPICKLE_OR_STRUCTURE_VALIDATION' if len(raw)>=2 and raw[0]==128 and raw[1]<=5 else 'OPAQUE_RUNTIME_CACHE_BYTES_NOT_PARSED'
   row['pickle_protocol_prefix_byte']=raw[1] if len(raw)>=2 and raw[0]==128 and raw[1]<=5 else None
  if ext=='.py':
   prior=full.get(h);row['prior_complete_body_evidence']=prior
   row['semantic_review']='EXACT_HASH_ALIAS_TO_PREVIOUS_COMPLETE_BODY' if prior else 'NEW_SOURCE_BODY_REQUIRES_FULL_READING'
  rows.append(row);groups.setdefault(h,[]).append(row)
 assert not errors,errors
 identities=[]
 for h,rs in sorted(groups.items()):
  identities.append(dict(sha256=h,bytes=rs[0]['hash_bytes'],extensions=sorted({r['extension'] for r in rs}),paths=[r['path'] for r in rs],
   extended_paths=[r['extended_path'] for r in rs],source_capture_path=rs[0].get('source_capture_path'),
   previous_complete_source_evidence=rs[0].get('prior_complete_body_evidence'),semantic_review=rs[0]['semantic_review']))
 md=[r for r in identities if '.md' in r['extensions']]
 metadata=[r for r in identities if any(e in ('.json','.xml') for e in r['extensions'])]
 py=[r for r in identities if '.py' in r['extensions']]
 result=dict(scope='FIXED169_RAW_BYTE_HASHES_ONLY',input_scope=str(SCOPE),input_scope_sha256=EXPECTED,paths=169,total_raw_bytes=sum(r['hash_bytes'] for r in rows),
  unique_hashes=len(groups),records=rows,identities=identities,shared_source_rows=len(team),shared_source_sha256=sha(shared.read_bytes()),
  original_cutoff_unchanged=True,errors=errors,target_executions=0,target_imports=0,pickle_decodes=0,cache_loads=0,image_decodes=0,scientific_array_decodes=0,canonical_catalog_changes=0)
 path=a.out/'CEAROI_PHYS_LOG_availability-hash-manifest_v1.json';path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 for name,rr in [('markdown',md),('metadata',metadata),('python',py)]:
  data=dict(scope='FIXED169_'+name.upper()+'_EXACT_HASH_SUBSET',parent_manifest=str(path),parent_manifest_sha256=sha(path.read_bytes()),path_count=sum(len(r['paths']) for r in rr),identities=len(rr),source_bytes=sum(r['bytes'] for r in rr),records=rr)
  (a.out/('CEAROI_PHYS_LOG_availability-'+name+'-scope_v1.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(dict(paths=169,bytes=result['total_raw_bytes'],unique_hashes=len(groups),markdown_paths=sum(len(r['paths']) for r in md),markdown_hashes=len(md),metadata_hashes=len(metadata),python_hashes=len(py),python_known=sum(bool(r['previous_complete_source_evidence']) for r in py),manifest_sha256=sha(path.read_bytes()),shared_rows=len(team),errors=errors)),flush=True)

if __name__=='__main__':dispatch(main)
