"""Index immediate local imports of reviewed dynamic sources, never import modules."""
import ast, csv, hashlib, json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit=Path(__file__).parent
    cohort=json.loads((audit/'CEAROI_PHYS_LOG_carrand-dynamic-coverage_v1.json').read_text(encoding='utf-8-sig'))['records']
    known={r['sha256'].lower():r for r in csv.DictReader((audit/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig'))}
    bases=[a.root/'ChatGPT/model_update_review_20261009/tools',a.root/'v3_new_world/modeling/scripts',a.root/'ChatGPT']
    found={}; external=set(); edges=[]
    for row in cohort:
        p=Path(row['path']); raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256']
        tree=ast.parse(raw.decode('utf-8-sig'))
        for n in ast.walk(tree):
            names=[n.module] if isinstance(n,ast.ImportFrom) and n.module else [x.name for x in n.names] if isinstance(n,ast.Import) else []
            for name in names:
                rel=Path(*name.split('.')).with_suffix('.py'); candidates=[p.parent/rel,*[b/rel for b in bases]]
                child=next((q for q in candidates if q.is_file()),None)
                if child is None:external.add(name);continue
                data=child.read_bytes();h=hashlib.sha256(data).hexdigest(); edges.append(dict(importer=row['sha256'],name=name,path=str(child),sha256=h))
                if h not in found:found[h]=dict(path=str(child),sha256=h,bytes=len(data),shared_state=known.get(h,{}).get('semantic_review','PENDING_LOCAL_DEPENDENCY_BODY_REVIEW'),imported_by=[])
                found[h]['imported_by'].append(p.name)
    out=dict(records=list(found.values()),edges=edges,external_or_unresolved_module_names=sorted(external),scope='Immediate AST imports only, not profile-selected dynamic source closure',targets_executed=False)
    (a.out/'CEAROI_PHYS_LOG_dynamic-import-dependencies_v1.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(immediate_local=len(found),pending=sum(r['shared_state'].startswith('PENDING') for r in found.values()),external_or_unresolved=len(external))))
if __name__=='__main__':dispatch(main)
