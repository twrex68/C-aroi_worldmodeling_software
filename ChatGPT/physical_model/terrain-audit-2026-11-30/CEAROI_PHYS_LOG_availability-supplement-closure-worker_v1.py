"""Close fixed169 hash roles and complete fixed12 metadata reading, no targets run."""
import collections
import hashlib
import json
import ntpath
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

A=Path(__file__).parent
HASH=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/availabilityhash_r1/out/CEAROI_PHYS_LOG_availability-hash-manifest_v1.json')
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/availabilitymeta_r1/out/CEAROI_PHYS_LOG_availability-metadata-reading-index_v1.json')
NOTES={
'85b12c4d7ec4dcb24ca499cfae7f8935d3dbd5f8eb842f51df114dbb428b1f9d':'Collapse stage completion manifest: exact code/input/output identifiers and stage-level gates, but acceptance_state REVIEW_PENDING. Not terrain accepted or full prescribed network certified.',
'4aaf5392fa3bffbb58f380ff35e60896df1ae7683c92c26604cac9876b95733b':'Final integrity completion manifest: historical v8 producer/native-source context, exact metadata hash links and stage gates, REVIEW_PENDING retained; actual arrays not opened.',
'71af43679642b154e1c7655ef1e02deb2bbd783d1c3f995d14b1cf1d8e72050f':'IGN ISO19115 lot metadata, RGEALTI2.0 ASC5m Lambert93 IGN69 edition20210419, October2021 processing and2019-2020 archive period. Mixed sources and broad lot extent; apparent cm-unit anomaly in supplemental accuracy retained, no tile/site qualification inferred.',
'f449ac56eb8215da87b7018edafa19505f66a816d636e1099c57f0c2b66af721':'Collapse historical tracked run v2 producer36521f30 return0/37s with exact directory-input inventories and outputs. Recorded environment and integrator authority remain historical claims; metadata links verified only inside finite12.',
'4199521bb881e960317f0877322f30c36322753911a975a93354da765cd87e2b':'Integrity historical tracked run v8 producer43f68eec return0/118.9s, consumes collapse41fc259 and native-source context. Full baseline plus all literal parsed metadata transition read; linked arrays and run log not opened.',
'05f6ba80879ba1d22f26a0e8a90f9a7a0a7a82f48f8417b559b274f1b0222072':'Collapse stage readback: exact source/protected/selected water/local outlet gates, no effective release,48/96/128context closure0. Explicitly not full prescribed-network or final visual certification.',
'5c919ca9b81a2229dcc139ddaf83ec2a4ae5cc936bdbfbe5a17eb7613646b12b':'Integrity stage readback distinguishes effective protect unchanged from798 raw source-protect changes and97084 released ring cells; local closure0/deepening330.18m, explicit limited certification.',
'e97670468ed5a2f7a1fafc8db346b2b1e5c082f858c4d3aba28bdbcfda8d240d':'Historical coarse native collapse report limit1100/talus35,7943lowered cells, exact water/source gates, seven-window depression tests and29above-talus cells remaining. Recorded native-km resolution is not50m, no current parameter adoption.',
'50082bc0a99f6ebbdebf543db0f67ac67a5cb489ff8208abd1ec4b89a5906244':'Historical coarse native integrity report: provisional L8,150m ordinary versus800m mountain cut caps,638563cut/479652fill pixels,2816residual depressions and581218km2 unresolved despite locked/source gates. One-cell flood paths atkm grain, not completed realistic50m terrain.',
'fdd2e3c406eeada8ca567841bd0ac1ab47ae180838fb78f43623d35d9951500d':'InteriorsA v11 floor/pass shaping, coarse1.871km grain,crest cap/taper/noise and52passes44blocked. Exact named lakes/native controls, output0c182148 andchanged142531. No authored-current elevations or physical realism inferred.',
'ed4c1a90ca7934390a8e286b2fedf4bf505490feda66daadb9d8463bf5e61afd':'InteriorsB2 consumes Ba87d6af,8candidateoutlets carved, oversized basins excluded, maxroute1179.3km,824km2fill79.0854km3. Slope/notch gates differ from turns: maximum133.2degree after smoothing. Historical metadata, not complete catchment/50m proof.',
'a2ce218095a0d1b9ac78c83527ebb041085bd87b9507863c62d5181e9d7d10f7':'InteriorsB consumes A0c182148 and outputs a87d6af;16candidateoutlets,2984km2fill778.6589km3 incl one explicit basin-mask fallback and100m texture. Turn maximum155.8degree despite slope gates. Current adoption/realism not established.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 hb=HASH.read_bytes();ib=INDEX.read_bytes()
 assert sha(hb)=='704e31803e85b7d6c489d77e8544e6e16a5e5cf8c400a857cd0edd0a5d199353'
 assert sha(ib)=='7cf31f28a85d774915db50df0ce9222996099c37277846e35248480b2a17d8c6'
 h=json.loads(hb);j=json.loads(ib);assert len(h['records'])==169 and len(j['records'])==12 and len(j['packets'])==16
 progress=A/'CEAROI_PHYS_LOG_availability-metadata-reading-progress_v1.md'
 assert 'completesall16packets000-015 andall12metadataidentities' in progress.read_text(encoding='utf-8-sig')
 byhash={};read=set();packets=[]
 for p in j['packets']:
  b=Path(p['path']).read_bytes();assert sha(b)==p['sha256'] and len(b)==p['bytes']
  packets.append(dict(**p,semantic_review='ALL_METADATA_PACKET_CONTENT_READ'))
 metadata=[];parsed={}
 for r in j['records']:
  b=Path(r['source_capture_path']).read_bytes();assert sha(b)==r['sha256'] and len(b)==r['bytes']
  bs=r['baseline_sha256'];assert bs is None or bs in read
  actual=Path(r['extended_paths'][0]).read_bytes();assert sha(actual)==r['sha256'] and len(actual)==r['bytes']
  row=dict(r,semantic_review='COMPLETE_METADATA_BODY_READ' if bs is None else 'COMPLETE_METADATA_BASELINE_AND_LITERAL_DELTA_READ',semantic_note=NOTES[r['sha256']],
    packet_spans=[p['number'] for p in j['packets'] if r['sha256'] in p['sources']],fresh_original_hash_matches=True)
  metadata.append(row);byhash[r['sha256']]=row;read.add(r['sha256'])
  if '.json' in r['extensions']:parsed[ntpath.dirname(r['paths'][0])+'|'+ntpath.basename(r['paths'][0])]=json.loads(b.decode('utf-8-sig'))
 links=[]
 for r in metadata:
  if ntpath.basename(r['paths'][0])!='COMPLETE.json':continue
  folder=ntpath.dirname(r['paths'][0]);complete=parsed[folder+'|COMPLETE.json']
  for name in ('PROVENANCE.json','READBACK.json','collapse.json' if 'sea_cliff_collapse_' in folder else 'integrity.json'):
   match=next(v for v in metadata if v['paths'][0]==ntpath.join(folder,name));assert complete['output_hashes'][name]==match['sha256']
   links.append(dict(from_sha256=r['sha256'],output_name=name,to_sha256=match['sha256'],exact_metadata_link=True))
 records=[]
 for r in h['records']:
  row=dict(r);ext=r['extension']
  if ext in ('.json','.xml'):row['semantic_review']=byhash[r['sha256']]['semantic_review'];row['semantic_note']=byhash[r['sha256']]['semantic_note']
  elif ext=='.py':
   assert r['prior_complete_body_evidence'];b=Path(r['extended_path']).read_bytes();assert sha(b)==r['sha256'] and len(b)==r['hash_bytes']
   row['semantic_review']='EXACT_HASH_ALIAS_TO_PREVIOUS_COMPLETE_BODY';row['new_source_identity_credit']=0
  elif ext=='.md':row['semantic_review']='ASSIGNED_TO_PROCESS_READER_NOT_REVIEWED_BY_DATA_AGENT'
  elif ext in ('.nbc','.nbi'):row['semantic_review']='RAW_HASH_AND_PREFIX_ONLY_RUNTIME_CACHE_NO_UNPICKLE';row['source_semantic_credit']=0
  elif ext=='.jpg':row['semantic_review']='RAW_HASH_ONLY_IMAGE_NOT_DECODED'
  else:raise AssertionError(ext)
  records.append(row)
 result=dict(scope='FIXED169_AVAILABILITY_HASH_AND_DATA_METADATA_CLOSURE',input_manifest=str(HASH),input_manifest_sha256=sha(hb),metadata_index=str(INDEX),metadata_index_sha256=sha(ib),
  paths=169,raw_bytes=h['total_raw_bytes'],unique_hashes=h['unique_hashes'],records=records,metadata_records=metadata,metadata_packets=packets,metadata_links=links,
  new_source_bodies=0,python_alias_paths=6,python_existing_hashes=4,metadata_hashes_read=12,metadata_raw_bytes=200271,
  cache_paths_hash_only=126,cache_unique_hashes=len({r['sha256'] for r in records if r['extension'] in ('.nbi','.nbc')}),
  markdown_paths_delegated=24,markdown_unique_hashes=16,markdown_semantics_owned_by='audit_process_literature',image_paths_hash_only=1,
  detailed_metadata_progress=str(progress),detailed_metadata_progress_sha256=sha(progress.read_bytes()),
  shared_source_rows=h['shared_source_rows'],shared_source_sha256=h['shared_source_sha256'],target_imports=0,target_executions=0,pickle_decodes=0,
  scientific_array_decodes=0,image_decodes=0,shared_csv_writes=0,canonical_inventory_changes=0,errors=[])
 dest=a.out/'CEAROI_PHYS_LOG_availability-data-coverage_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps({k:v for k,v in result.items() if k not in ('records','metadata_records','metadata_packets','metadata_links')}),flush=True)

if __name__=='__main__':dispatch(main)
