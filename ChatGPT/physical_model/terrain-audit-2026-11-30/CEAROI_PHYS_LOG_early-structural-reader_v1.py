"""Early L1-L3 structural bodies and variants, source-only."""
import ast,csv,difflib,hashlib,json,re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch
PAT=re.compile(r'^(?:l1_.*|l2_.*|l3_(?:continent.*|topography|topo_bathy|bathymetry|elevation|erode_rf1|fluvial_rf1|opstruct|pit_fill|build|range_promote|ranges_from_circles|sil_craters|partition|districts.*|district_targets)|_bak_l3_.*|topography|elevation)$')
def normal(path):
    text=path.read_text(encoding='utf-8-sig');tree=ast.parse(text)
    funcs=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body=n.body[1:]
    for n in tree.body:
        if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):funcs.append(dict(name=n.name,line=n.lineno,end=n.end_lineno))
    return ast.unparse(tree),funcs,len(text.splitlines())
def main(a):
    assert declared.record()['declaration']['no_world_region']
    src=Path(__file__).parent/'CEAROI_PHYS_LOG_remaining-hint-coverage_v1.csv'
    rows=[r for r in csv.DictReader(src.open(encoding='utf-8-sig')) if PAT.fullmatch(r['family'])]
    rows.sort(key=lambda r:(r['family'], int(re.search(r'_v(\d+)',Path(r['path']).name)[1]) if re.search(r'_v(\d+)',Path(r['path']).name) else r['path']))
    old={};records=[]
    with (a.out/'CEAROI_PHYS_LOG_early-structural-operations_v1.txt').open('w',encoding='utf-8') as f:
        for r in rows:
            p=Path(r['path']);raw=p.read_bytes();sha=hashlib.sha256(raw).hexdigest();assert sha==r['sha256']
            norm,funcs,lines=normal(p);family=r['family'];rec=dict(path=str(p),family=family,sha256=sha,lines=lines,functions=funcs)
            f.write('\n### '+json.dumps(rec,ensure_ascii=False)+'\n')
            if family in ('terrain_history','terrain_basins'):
                prior=a.root/'ChatGPT/world_model'/p.name
                base=normal(prior)[0];rec['compared_to']=str(prior);rec['comparison']='snapshot minus current, not chronology'
                f.write('\n'.join(difflib.unified_diff(base.splitlines(),norm.splitlines(),fromfile=str(prior),tofile=str(p),n=3,lineterm=''))+'\n')
            elif family in old:
                prior,base=old[family];rec['compared_to']=prior
                f.write('\n'.join(difflib.unified_diff(base.splitlines(),norm.splitlines(),fromfile=prior,tofile=str(p),n=3,lineterm=''))+'\n')
            else:f.write(norm+'\n')
            old[family]=(str(p),norm);records.append(rec)
    (a.out/'CEAROI_PHYS_LOG_early-structural-map_v1.json').write_text(json.dumps(dict(records=records,world_cells_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    print(json.dumps(dict(files=len(records),world_cells_read=False)))
if __name__=='__main__':dispatch(main)