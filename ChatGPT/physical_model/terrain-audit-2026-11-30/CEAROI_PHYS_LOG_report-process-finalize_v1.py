"""Fresh custody closure of110 actually read documentary reports, no target execution."""
import hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
A=Path(__file__).parent
R=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r41/out/CEAROI_PHYS_LOG_report-process-roster_v1.json')
EXPECTED='f696b763b9612600f8a872b9eabb9a23cce01e3cd41bb13718dcdbba133f5f6c'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
 assert declared.record()['declaration']['no_world_region']
 assert sha(R)==EXPECTED
 d=json.loads(R.read_text(encoding='utf-8'))
 assert sha(Path(d['capture']))==d['capture_sha256']
 progress=(A/'CEAROI_PHYS_LOG_report-process-read-progress_v1.txt').read_text(encoding='utf-8-sig')
 read={int(x) for x in re.findall(r'(?m)^\s*(\d{1,3})\b',progress)}
 assert read==set(range(49)),sorted(read)
 for p in d['packets']:
  assert sha(Path(p['path']))==p['sha256']
 for r in d['records']:
  assert sha(Path(r['path']))==sha(Path(r['retained_original']))==r['sha256']
  assert Path(r['path']).stat().st_size==r['bytes']
  r['semantic_state']='COMPLETE_DOCUMENT_BODY_READ'
  r['reading_packet_indices']=[p['index'] for p in d['packets'] if r['number'] in p['document_numbers']]
 d.update(scope='ACTUAL_DOCUMENT_BODY_READING_REPORT140_249',roster_sha256=EXPECTED,actual_packets_read=49,actual_documents_read=110,source_code_coverage_increment=0,semantic_evidence=str(A/'CEAROI_PHYS_LOG_report-process-evidence_v1.md'),semantic_evidence_sha256=sha(A/'CEAROI_PHYS_LOG_report-process-evidence_v1.md'),progress_sha256=sha(A/'CEAROI_PHYS_LOG_report-process-read-progress_v1.txt'),limits='Source documents only. Reports claims are not freshly reopened numerical arrays, historical runtime adoption or new authority. No linked-array, imagery, provider, test or target execution.')
 name='CEAROI_PHYS_LOG_report-process-semantic-coverage_v1.json'
 raw=json.dumps(d,ensure_ascii=False,indent=2)+'\n'
 (a.out/name).write_text(raw,encoding='utf-8');(A/name).write_text(raw,encoding='utf-8')
 print(json.dumps(dict(count=110,source_bytes=d['source_bytes'],packets=49,coverage_sha256=sha(A/name),evidence_sha256=d['semantic_evidence_sha256'],source_code_coverage_increment=0)))
if __name__=='__main__':dispatch(main)
