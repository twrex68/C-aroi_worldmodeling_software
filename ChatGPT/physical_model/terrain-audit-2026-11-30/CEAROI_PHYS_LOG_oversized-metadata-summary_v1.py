"""Inspect only retained derived metadata summaries, never data payloads."""
import gzip,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
def main(a):
    assert declared.record()['declaration']['no_world_region']
    p=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r68/out/CEAROI_PHYS_LOG_oversized-metadata-documents_v2.jsonl.gz')
    summaries=[]
    with gzip.open(p,'rt',encoding='utf-8') as f:
        for line in f:
            j=json.loads(line)
            summaries.append(dict(path=j['path'],status=j['status'],error=j['error'],header=j['header'],features_streamed=j['features_streamed'],member_keys=j['member_keys'],reference_count=len(j['declared_references']),reference_sample=j['declared_references'][:8]))
    (a.out/'CEAROI_PHYS_LOG_oversized-metadata-schema-summary_v1.json').write_text(json.dumps(summaries,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps([dict(file=Path(r['path']).name,status=r['status'],error=r['error'],features=r['features_streamed'],refs=r['reference_count']) for r in summaries]))
if __name__=='__main__':dispatch(main)
