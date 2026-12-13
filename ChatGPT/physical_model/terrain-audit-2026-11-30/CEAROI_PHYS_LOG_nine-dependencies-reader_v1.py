"""Capture only nine explicitly assigned local dependency source bodies."""
import hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
NAMES=['inspect_carrand_source_support_v1','verify_carrand_context_land_v1','verify_carrand_context_land_v2','adopt_saral_feature_cuts_v2','build_carrand_lone_context_v1','build_carrand_enclosed_holes_v1','build_carrand_estuary_review_v1','survey_carrand_relief_v1','prepare_carrand_region143_noise_v2']
def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=a.root/'ChatGPT/model_update_review_20261009/tools'; rows=[]
    for name in NAMES:
        p=base/(name+'.py'); raw=p.read_bytes(); text=raw.decode('utf-8-sig'); h=hashlib.sha256(raw).hexdigest()
        dest=a.out/('CEAROI_PHYS_LOG_dependency-'+name+'_v1.txt')
        dest.write_text('SOURCE_PATH '+str(p)+'\nSHA256 '+h+'\nCOMPLETE_LITERAL_BODY\n'+text,encoding='utf-8')
        rows.append(dict(path=str(p),sha256=h,bytes=len(raw),lines=len(text.splitlines()),capture=str(dest),state='CAPTURED_PENDING_BODY_REVIEW'))
    (a.out/'CEAROI_PHYS_LOG_nine-dependency-index_v1.json').write_text(json.dumps(dict(records=rows,targets_executed=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(captured=len(rows),source_bytes=sum(r['bytes'] for r in rows),targets_executed=False)))
if __name__=='__main__':dispatch(main)
