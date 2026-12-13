"""Hash-named retained source actual statements and exact aliases; no imports."""
import ast,csv,difflib,hashlib,json
from pathlib import Path
from collections import Counter
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def norm(p):
    raw=p.read_bytes();text=raw.decode('utf8-sig' if False else 'utf-8-sig');t=ast.parse(text)
    for n in ast.walk(t):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body=n.body[1:]
    return ast.unparse(t),[n.name for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))]
def group(names):
    if 'assess_generated_morphology' in names:return 'district_carver'
    if 'check_grid' in names:return 'grid_producer'
    if 'neighbour_faces' in names:return 'face_checker'
    if 'carve_task' in names:return 'carve_scheduler'
    if 'build_one' in names:return 'panel_worker'
    if 'native_grade' in names:return 'terrain_surface'
    if 'build_surface' in names:return 'terrain_surface'
    if 'adjust' in names:return 'adjustments'
    if 'repair' in names:return 'repair'
    if 'graduated' in names:return 'graduated'
    if 'batches' in names:return 'batch_builder'
    if 'raw_receivers' in names:return 'raw_receivers_checker'
    if names in (['check','run'],):return 'check_run'
    if 'geometry' in names:return 'geometry'
    if 'geography_inputs' in names:return 'geography_survey'
    return '|'.join(names)
def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows=list(csv.DictReader((Path(__file__).parent/'CEAROI_PHYS_LOG_hash-snapshot-aliases_v1.csv').open(encoding='utf-8-sig')))
    expanded=[]
    for r in rows:
        p=Path(r['retained_path']);assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'];s,n=norm(p)
        expanded.append((group(n),r,s,n))
    expanded.sort(key=lambda x:(x[0],x[1]['sha256']))
    old={};records=[]
    with (a.out/'CEAROI_PHYS_LOG_hash-snapshot-operations_v1.txt').open('w',encoding='utf8') as f:
        for family,r,s,n in expanded:
            rec=dict(path=r['retained_path'],sha256=r['sha256'],family=family,names=n,exact_named_aliases=r['exact_named_aliases'],comparison_role='reading compression only, not chronological lineage')
            if family=='district_carver':
                p=a.root/'ChatGPT/world_model/district_carver.py';old[family]=(str(p),norm(p)[0])
            f.write('\n### '+json.dumps(rec,ensure_ascii=False)+'\n')
            if family in old:
                prev,t=old[family];rec['compared_to']=prev
                f.write('\n'.join(difflib.unified_diff(t.splitlines(),s.splitlines(),fromfile=prev,tofile=r['retained_path'],n=3,lineterm=''))+'\n')
            else:f.write(s+'\n')
            old[family]=(r['retained_path'],s);records.append(rec)
    (a.out/'CEAROI_PHYS_LOG_hash-snapshot-source-map_v1.json').write_text(json.dumps(dict(records=records,counts=dict(Counter(x[0] for x in expanded)),world_cells_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(dict(files=len(records),world_cells_read=False)))
if __name__=='__main__':dispatch(main)