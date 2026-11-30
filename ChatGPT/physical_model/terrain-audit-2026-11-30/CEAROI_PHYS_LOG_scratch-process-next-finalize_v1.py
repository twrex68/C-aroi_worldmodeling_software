"""Fresh exactsource/body-reading custody closure, source-only metadata."""
import hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
INDEX=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r48/out/CEAROI_PHYS_LOG_scratch-process-next-source-reading-index_v1.json')
EXPECTED='b687c2432fcb4d51b5d1505e8d1b588f63425f92fb782d39382c03cd4f321185'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 assert sha(INDEX)==EXPECTED
 d=json.loads(INDEX.read_text(encoding='utf-8'));assert len(d['identities'])==161
 progress=(A/'CEAROI_PHYS_LOG_scratch-process-next-read-progress_v1.txt').read_text(encoding='utf-8-sig')
 actual={int(n) for n in re.findall(r'(?m)^\s*(\d{3}) COMPLETE',progress)};assert actual==set(range(58))
 for p in d['packets']:assert sha(Path(p['path']))==p['sha256']
 seen=set();records=[]
 for r in d['identities']:
  assert sha(Path(r['path']))==sha(Path(r['source_capture_path']))==r['sha256']
  assert Path(r['path']).stat().st_size==r['bytes']
  mode=r['mode'];assert mode in ('FULL_BASELINE','ALL_LITERAL_SOURCE_DELTAS')
  if mode=='ALL_LITERAL_SOURCE_DELTAS':assert r['baseline_sha256'] in seen
  row=dict(r,semantic_review='COMPLETE_SOURCE_BODY_READ' if mode=='FULL_BASELINE' else 'COMPLETE_LITERAL_BASELINE_AND_ALL_DELTAS_READ',actual_reading_packets=[p['number'] for p in d['packets'] if r['sha256'] in p['sources']],semantic_evidence='CEAROI_PHYS_LOG_scratch-process-next-source-evidence_v1.md',physical_acceptance='NOT_INFERRED',target_execution='NOT_EXECUTED_BY_AUDIT')
  records.append(row);seen.add(r['sha256'])
 result=dict(scope='COMPLETED_EXACT_SCRATCH_PROCESS_FOLLOWUP161_SOURCE_ONLY',source_index=str(INDEX),source_index_sha256=EXPECTED,exact_count=161,source_bytes=sum(r['bytes'] for r in records),families=d['families'],actual_packets_read=58,records=records,packet_hashes=d['packets'],evidence_sha256=sha(A/'CEAROI_PHYS_LOG_scratch-process-next-source-evidence_v1.md'),progress_sha256=sha(A/'CEAROI_PHYS_LOG_scratch-process-next-read-progress_v1.txt'),fresh_rehash_matches=161,errors=[],target_imports=0,target_executions=0,world_arrays_read=0)
 name='CEAROI_PHYS_LOG_scratch-process-next-source-coverage_v1.json';raw=json.dumps(result,ensure_ascii=False,indent=2)+'\n';(a.out/name).write_text(raw,encoding='utf-8');(A/name).write_text(raw,encoding='utf-8')
 print(json.dumps(dict(count=161,source_bytes=result['source_bytes'],full=sum(r['mode']=='FULL_BASELINE' for r in records),deltas=sum(r['mode']!='FULL_BASELINE' for r in records),coverage_sha256=sha(A/name),errors=[])))
if __name__=='__main__':dispatch(main)
