"""Retain exact remaining construction/render reference bodies for direct reading only."""
import ast, hashlib, json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    paths=['ChatGPT/world_model/evidence/fv31/form.py','ChatGPT/world_model/evidence/fv32/relief.py','v3_new_world/modeling/scripts/c1_dem_anchors_v7.py','v3_new_world/modeling/scripts/cearoi_render_v2.py','v3_new_world/modeling/scripts/cearoi_f5_metrics_v4.py']
    records=[]
    with (a.out/'CEAROI_PHYS_LOG_f3-helper-operative-view_v1.txt').open('w',encoding='utf-8') as f:
        for rel in paths:
            p=a.root/rel; raw=p.read_bytes(); tree=ast.parse(raw.decode('utf-8-sig'))
            r=dict(path=str(p),sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),state='PENDING_ACTUAL_BODY_REVIEW',imports=[ast.unparse(n) for n in ast.walk(tree) if isinstance(n,(ast.Import,ast.ImportFrom))]); records.append(r)
            for n in ast.walk(tree):
                if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str): n.body=n.body[1:]
            f.write('\n### '+json.dumps(r,ensure_ascii=False)+'\n'+ast.unparse(tree)+'\n')
    (a.out/'CEAROI_PHYS_LOG_f3-helper-source-map_v1.json').write_text(json.dumps(dict(records=records,targets_executed=False,world_arrays_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(sources=len(records),targets_executed=False)))
if __name__=='__main__':dispatch(main)
