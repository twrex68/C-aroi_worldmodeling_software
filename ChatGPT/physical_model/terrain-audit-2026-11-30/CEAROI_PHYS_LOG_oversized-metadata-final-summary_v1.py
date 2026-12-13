"""Combine only complete strict JSON parses and expose compact declared file/schema facts."""
import gzip,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(a):
    assert declared.record()['declaration']['no_world_region']
    records=[];inputs=[]
    for sub,name in [('code_r68','CEAROI_PHYS_LOG_oversized-metadata-documents_v2.jsonl.gz'),('code_r71','CEAROI_PHYS_LOG_oversized-metadata-documents_v3.jsonl.gz')]:
        p=BASE/sub/'out'/name;inputs.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
        with gzip.open(p,'rt',encoding='utf-8') as f:
            for line in f:
                r=json.loads(line)
                if r['status']!='PARSED_STRICT_COMPLETE':continue
                h=r['header']
                file_refs=[x for x in r['declared_references'] if re.search(r'\.(?:npy|npz|tif|tiff|vrt|json|py)$',x['value'],re.I)]
                counts={}
                for x in r['declared_references']:counts[x['key_path']]=counts.get(x['key_path'],0)+x['count']
                records.append(dict(path=r['path'],metadata_identity=r['metadata_identity'],schema=h.get('schema'),producer=h.get('producer'),generation=h.get('generation'),sheet=h.get('sheet'),layout=h.get('layout_id'),baseline_generation_for_control_attrs=h.get('baseline_generation_for_control_attrs'),features_streamed=r['features_streamed'],inputs=h.get('inputs'),declared_file_references=file_refs,reference_key_counts=counts,member_keys=r['member_keys']))
    assert len(records)==10 and len({r['path'] for r in records})==10
    result=dict(records=records,input_indexes=inputs,parse_complete=10,geometries_interpreted=0,payloads_hashed=0,world_cells_read=0,strict551_resolved=0,strict_remaining=551,currentness_changes=0)
    (a.out/'CEAROI_PHYS_LOG_oversized-metadata-final-summary_v1.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps([dict(file=Path(r['path']).name,features=r['features_streamed'],file_references=r['declared_file_references']) for r in records]))
if __name__=='__main__':dispatch(main)
