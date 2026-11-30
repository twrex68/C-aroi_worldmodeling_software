"""Read remaining hinted numerical source only, never import producers."""
import ast,csv,difflib,hashlib,json,re
from pathlib import Path
from collections import Counter
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def normalize(p):
    raw=p.read_bytes();t=ast.parse(raw.decode('utf-8-sig'))
    for n in ast.walk(t):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body=n.body[1:]
    return raw,ast.unparse(t),[n.name for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))]

def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=list(csv.DictReader((Path(__file__).parent/'CEAROI_PHYS_LOG_remaining-hint-coverage_v1.csv').open(encoding='utf-8-sig')))
    records=[];selected=[]
    for r in rows:
        if r['category_heuristic_not_semantic']!='possible_numerical_approach_REQUIRES_READING':continue
        p=Path(r['path'])
        if 'model_update_review_20261009' in str(p) or p.suffix.lower()!='.py':continue
        raw,s,n=normalize(p);assert hashlib.sha256(raw).hexdigest()==r['sha256']
        # Named same operations grouped only for reading, never inferred chronological lineage.
        stem=re.sub(r'_r\d+_source$','',p.stem)
        family=re.sub(r'_v\d+$','',stem)+'|'+','.join(n)
        selected.append((family,str(p),r,s,n))
    old={}
    with (a.out/'CEAROI_PHYS_LOG_remaining-numeric-operations_v1.txt').open('w',encoding='utf-8') as f:
        for family,path,r,s,n in sorted(selected):
            rec=dict(path=path,sha256=r['sha256'],family=family,names=n,status='PENDING_BODY_READING',comparison_not_chronology=True)
            f.write('\n### '+json.dumps(rec,ensure_ascii=False)+'\n')
            if family in old:
                prev,txt=old[family];rec['compared_to']=prev
                f.write('\n'.join(difflib.unified_diff(txt.splitlines(),s.splitlines(),fromfile=prev,tofile=path,n=3,lineterm=''))+'\n')
            else:f.write(s+'\n')
            old[family]=(path,s);records.append(rec)
    (a.out/'CEAROI_PHYS_LOG_remaining-numeric-source-map_v1.json').write_text(json.dumps(dict(records=records,counts=dict(Counter(r['family'] for r in records)),world_cells_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(source_files=len(records),world_cells_read=False)))
if __name__=='__main__':dispatch(main)
