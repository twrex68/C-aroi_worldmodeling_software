"""Retained morphology source-only body/delta extraction; no model imports."""
import ast,csv,difflib,hashlib,json,re
from pathlib import Path
from collections import Counter
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

PAT=re.compile(r'^(terrain|terrain2|valley|canyon|landform|coupled_landform|native_terrain|native_landforms|erosion)(?:_r\d+_source)?\.py$')

def main(a):
    assert declared.record()['declaration']['no_world_region']
    hint=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r2/out/CEAROI_PHYS_LOG_hint-identity-map_v1.csv')
    rows=[r for r in csv.DictReader(hint.open(encoding='utf-8')) if PAT.match(Path(r['path']).name)]
    rows.sort(key=lambda r:(PAT.match(Path(r['path']).name)[1],r['path']))
    old={};out=[];bodies={};counts=Counter()
    with (a.out/'CEAROI_PHYS_LOG_worker-operations_v1.txt').open('w',encoding='utf-8') as f:
        for r in rows:
            p=Path(r['path']);raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest()
            if sha!=r['sha256']:raise ValueError('Source changed '+str(p))
            text=raw.decode('utf-8-sig');tree=ast.parse(text)
            for n in ast.walk(tree):
                if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body=n.body[1:]
            family=PAT.match(p.name)[1];normal=ast.unparse(tree)
            rec=dict(path=str(p),sha256=sha,family=family,lines=len(text.splitlines()),functions=[])
            for n in tree.body:
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                    h=hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest()
                    rec['functions'].append(dict(name=n.name,sha256=h,line=n.lineno,end=n.end_lineno))
            f.write('\n### '+json.dumps(rec,ensure_ascii=False)+'\n')
            if family in old:
                prev,txt=old[family];rec['compared_to']=prev
                f.write('\n'.join(difflib.unified_diff(txt.splitlines(),normal.splitlines(),fromfile=prev,tofile=str(p),n=3,lineterm=''))+'\n')
            else:f.write(normal+'\n')
            old[family]=(str(p),normal);counts[family]+=1;out.append(rec)
    (a.out/'CEAROI_PHYS_LOG_worker-source-map_v1.json').write_text(json.dumps(dict(records=out,counts=dict(counts),world_cells_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(files=len(rows),counts=dict(counts),world_cells_read=False)),flush=True)

if __name__=='__main__':dispatch(main)
