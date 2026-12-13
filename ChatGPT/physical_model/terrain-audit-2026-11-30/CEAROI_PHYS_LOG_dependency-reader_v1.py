"""Immediate fjord/mountain/refinement dependency source only, no producer import."""
import ast,csv,difflib,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    known={r['sha256'] for r in csv.DictReader((audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig'))}
    ev=a.root/'ChatGPT/world_model/evidence'
    paths=[]
    for rel in ('fa33','fs34','rr46/fjord'):
        paths.extend((ev/rel).glob('*.py'))
    paths.extend([ev/'lh37/carve.py',Path('F:/LP-terrain/ChatGPT/world_model/evidence/fr48/o2198_fit.py'),Path('F:/LP-terrain/ChatGPT/world_model/evidence/fr48/o2198_verify.py'),Path('F:/LP-terrain/ChatGPT/world_model/evidence/lc85/refine_edge.py'),Path('F:/LP-terrain/ChatGPT/world_model/evidence/ld52/readback.py')])
    seen=set();selected=[];records=[]
    for p in sorted(paths):
        raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest()
        if sha in known or sha in seen:continue
        seen.add(sha);t=ast.parse(raw.decode('utf-8-sig'))
        for n in ast.walk(t):
            if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body=n.body[1:]
        names=[n.name for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))]
        family=p.parent.name+'/'+re.sub(r'_r\d+_source$','',p.stem)
        selected.append((family,str(p),sha,ast.unparse(t),names))
    old={}
    with (a.out/'CEAROI_PHYS_LOG_dependency-operations_v1.txt').open('w',encoding='utf-8') as f:
        for family,path,sha,s,names in sorted(selected):
            rec=dict(path=path,sha256=sha,family=family,names=names,status='PENDING_BODY_READING',comparison_not_chronology=True)
            f.write('\n### '+json.dumps(rec,ensure_ascii=False)+'\n')
            if family in old:
                prev,text=old[family];rec['compared_to']=prev
                f.write('\n'.join(difflib.unified_diff(text.splitlines(),s.splitlines(),fromfile=prev,tofile=path,n=3,lineterm=''))+'\n')
            else:f.write(s+'\n')
            old[family]=(path,s);records.append(rec)
    (a.out/'CEAROI_PHYS_LOG_dependency-source-map_v1.json').write_text(json.dumps(dict(records=records,world_cells_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(source_files=len(records),world_cells_read=False)))
if __name__=='__main__':dispatch(main)
