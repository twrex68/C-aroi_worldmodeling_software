"""Literal source-only capture of the frozen 258-path syntax-role-unproven cohort."""
import difflib,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
COHORT=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakeclosure_r24/out/CEAROI_PHYS_LOG_lake-wrapper-syntax-role-unproven_v1.json')
def main(a):
    assert declared.record()['declaration']['no_world_region']
    records=json.loads(COHORT.read_text(encoding='utf-8-sig'))['identities'];groups={}
    for r in records:
        p=Path(r['path']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'];r['bytes']=len(raw)
        m=re.match(r'(.+)_v(\d+)$',p.stem);key=m[1] if m else p.stem;v=int(m[2]) if m else 0
        groups.setdefault(key,[]).append((v,r,raw.decode('utf-8-sig')))
    index=[]
    for key,rows in sorted(groups.items()):
        rows.sort();parts=[];prior=None
        for v,r,text in rows:
            parts+=['\nSOURCE_PATH '+r['path']+'\nSHA256 '+r['sha256']+'\n']
            if prior is None:parts+=['COMPLETE_LITERAL_BASELINE\n',text]
            else:parts+=['COMPLETE_LITERAL_DELTA\n',''.join(difflib.unified_diff(prior.splitlines(True),text.splitlines(True),n=3))]
            prior=text
        dest=a.out/('CEAROI_PHYS_LOG_syntax-body-'+key+'_v1.txt');dest.write_text(''.join(parts),encoding='utf-8')
        index.append(dict(family=key,capture=str(dest),capture_lines=len(''.join(parts).splitlines()),records=[dict(path=r['path'],sha256=r['sha256'],bytes=r['bytes'],state='CAPTURED_PENDING_BODY_REVIEW') for v,r,t in rows]))
    (a.out/'CEAROI_PHYS_LOG_syntax-body-index_v1.json').write_text(json.dumps(dict(groups=index,targets_executed=False,source_cohort=str(COHORT)),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(groups=len(groups),identities=len(records),source_bytes=sum(r['bytes'] for r in records),targets_executed=False)))
if __name__=='__main__':dispatch(main)
