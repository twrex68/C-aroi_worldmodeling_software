"""Read source text for the frozen dynamic cohort only; no imported target code."""
import ast, csv, difflib, hashlib, json, re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def operative(raw):
    t=ast.parse(raw.decode('utf-8-sig'))
    for n in ast.walk(t):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str): n.body=n.body[1:]
    return ast.unparse(t)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakeroles_r2/out/CEAROI_PHYS_LOG_lake-cohort_process_dynamic_v1.json')
    roster=json.loads(source.read_text(encoding='utf-8-sig')); groups={}
    for row in roster:
        p=Path(row['path']); m=re.match(r'(.+)_v(\d+)$',p.stem); key=m.group(1) if m else p.stem; row=dict(row,family=key,version=int(m.group(2)) if m else 0)
        groups.setdefault(key,[]).append(row)
    # The final small imported metric delta shares its actual complete v4 baseline.
    metric=a.root/'v3_new_world/modeling/scripts/cearoi_f5_metrics_v3.py'; mr=metric.read_bytes()
    roster_out=[]
    with (a.out/'CEAROI_PHYS_LOG_dynamic-operative-view_v1.txt').open('w',encoding='utf-8') as f:
        b=a.root/'v3_new_world/modeling/scripts/cearoi_f5_metrics_v4.py'; br=b.read_bytes()
        r=dict(path=str(metric),sha256=hashlib.sha256(mr).hexdigest(),family='imported_metrics3',compared_to=str(b),compared_sha256=hashlib.sha256(br).hexdigest(),state='PENDING_ACTUAL_BODY_REVIEW')
        f.write('\n### '+json.dumps(r,ensure_ascii=False)+'\n'+'\n'.join(difflib.unified_diff(operative(br).splitlines(),operative(mr).splitlines(),n=3,lineterm=''))+'\n');roster_out.append(r)
        for key,rows in sorted(groups.items()):
            previous=None
            for r in sorted(rows,key=lambda x:x['version'],reverse=True):
                raw=Path(r['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'],r['path']; text=operative(raw)
                r.update(state='PENDING_ACTUAL_BODY_REVIEW'); f.write('\n### '+json.dumps({k:v for k,v in r.items() if k in ('path','sha256','family','version','state')},ensure_ascii=False)+'\n')
                if previous:
                    r.update(compared_to=previous[0]['path'],compared_sha256=previous[0]['sha256']);f.write('\n'.join(difflib.unified_diff(previous[1].splitlines(),text.splitlines(),n=3,lineterm=''))+'\n')
                else:f.write(text+'\n')
                previous=(r,text);roster_out.append(r)
    (a.out/'CEAROI_PHYS_LOG_dynamic-source-map_v1.json').write_text(json.dumps(dict(records=roster_out,frozen_roster_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),targets_executed=False,world_arrays_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(sources=len(roster_out),families=len(groups),targets_executed=False)))
if __name__=='__main__':dispatch(main)
