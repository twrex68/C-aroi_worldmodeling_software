"""Source-only direct-import identity lookup for the frozen followup cohort."""
import ast,csv,hashlib,json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder=Path(__file__).parent
    cohort=json.loads((folder/'CEAROI_PHYS_LOG_process-followup-source-coverage_v1.json').read_text(encoding='utf-8-sig'))['records']
    rows=list(csv.DictReader((folder/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig',newline='')))
    reviewed={r['sha256']:r for r in rows};dependencies={};external=set()
    for r in cohort:
        p=Path(r['path']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256']
        tree=ast.parse(raw)
        names=set()
        for n in ast.walk(tree):
            if isinstance(n,ast.Import):names.update(x.name for x in n.names)
            elif isinstance(n,ast.ImportFrom) and n.module:names.add(n.module)
        roots=(p.parent,a.root/'v3_new_world/modeling/scripts',a.root/'ChatGPT')
        for name in names:
            choices=[root/Path(*name.split('.')).with_suffix('.py') for root in roots]
            found=next((q for q in choices if q.is_file()),None)
            if found is None:external.add(name);continue
            h=hashlib.sha256(found.read_bytes()).hexdigest();key=str(found)
            row=dependencies.setdefault(key,dict(path=key,sha256=h,importers=[],reviewed_by_hash=h in reviewed,review_state=reviewed.get(h,{}).get('semantic_review')))
            row['importers'].append(r['path'])
    result=dict(scope='Direct literal imports only; no target imports or execution, no dynamic import or transitive closure claim',dependencies=list(dependencies.values()),external_or_package_imports=sorted(external),source_count=len(cohort))
    dest=a.out/'CEAROI_PHYS_LOG_process-followup-dependencies_v1.json';dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(dependencies=len(dependencies),pending=[r for r in dependencies.values() if not r['reviewed_by_hash']],targets_executed=False)))
if __name__=='__main__':dispatch(main)
