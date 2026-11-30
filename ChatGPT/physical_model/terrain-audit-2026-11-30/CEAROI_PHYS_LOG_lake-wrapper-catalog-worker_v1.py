"""Source-only exact and literal-parameter template inventory, never target import."""
import ast
import copy
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def call_name(n):
    if isinstance(n, ast.Name): return n.id
    if isinstance(n, ast.Attribute): return call_name(n.value) + '.' + n.attr
    return ast.dump(n, include_attributes=False)


class Template(ast.NodeTransformer):
    def visit_Constant(self, n):
        return ast.copy_location(ast.Constant(value='LITERAL_' + type(n.value).__name__), n)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=a.root/'ChatGPT/model_update_review_20261009/tools'
    hintfile=Path(__file__).with_name('CEAROI_PHYS_LOG_remaining-hint-coverage_v1.csv')
    with hintfile.open(encoding='utf-8-sig', newline='') as stream:
        hints={str(Path(r['path'])).casefold():r for r in csv.DictReader(stream)}
    records=[]; groups=defaultdict(list); errors=[]
    for path in sorted(base.iterdir()):
        if path.suffix.lower() not in ('.py','.ps1'): continue
        raw=path.read_bytes(); source=raw.decode('utf-8-sig'); sha=digest(raw)
        r=dict(path=str(path),sha256=sha,bytes=len(raw),language=path.suffix,
               hint=hints.get(str(path).casefold()),semantic_state='PENDING_READING')
        if path.suffix=='.py':
            try:
                tree=ast.parse(source)
                r['calls']=sorted(set(call_name(n.func) for n in ast.walk(tree) if isinstance(n,ast.Call)))
                r['imports']=sorted(set(n.module or '' for n in ast.walk(tree) if isinstance(n,ast.ImportFrom)) | set(x.name for n in ast.walk(tree) if isinstance(n,ast.Import) for x in n.names))
                r['functions']=[dict(name=n.name,line=n.lineno,end=n.end_lineno) for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
                r['literal_map']=[dict(line=n.lineno,column=n.col_offset,type=type(n.value).__name__,value=repr(n.value)) for n in ast.walk(tree) if isinstance(n,ast.Constant)]
                r['dynamic_code_calls']=[dict(line=n.lineno,call=call_name(n.func),arguments=ast.unparse(n)) for n in ast.walk(tree) if isinstance(n,ast.Call) and call_name(n.func) in ('exec','eval','compile','subprocess.run','subprocess.Popen','os.system')]
                exact=ast.dump(tree,include_attributes=False)
                r['executable_ast_sha256']=digest(exact.encode())
                normalized=Template().visit(copy.deepcopy(tree))
                r['literal_template_sha256']=digest(ast.dump(normalized,include_attributes=False).encode())
                r['template_basis']='Exact AST including identifiers/operators/structure, only typed Constant values replaced; literals retained separately. Not semantic equivalence of arbitrary substituted programs.'
            except (SyntaxError,ValueError) as ex:
                r['error']=str(ex);errors.append(dict(path=str(path),error=str(ex)))
        else:
            r['literal_template_sha256']=sha
            r['template_basis']='PowerShell exact bytes only; no claimed parameter equivalence'
        groups[r.get('literal_template_sha256',sha)].append((r,source))
        records.append(r)
    out=a.out/'CEAROI_PHYS_LOG_lake-wrapper-catalog_v1.jsonl'
    with out.open('w',encoding='utf-8') as stream:
        for r in records: stream.write(json.dumps(r,ensure_ascii=False)+'\n')
    index=[]
    for k,members in groups.items():
        first,source=members[0]
        target=a.out/('CEAROI_PHYS_LOG_template-'+k[:16]+'_v1.txt')
        target.write_text('EXACT REPRESENTATIVE SOURCE '+first['path']+'\nSHA256 '+first['sha256']+'\n'+source,encoding='utf-8')
        index.append(dict(template=k,representative=str(target),members=[r['path'] for r,s in members],count=len(members),
            hint_members=[r['path'] for r,s in members if r['hint']],dynamic_members=[r['path'] for r,s in members if r.get('dynamic_code_calls')]))
    summary=dict(files=len(records),bytes=sum(r['bytes'] for r in records),templates=len(index),
        exact_asts=len(set(r.get('executable_ast_sha256',r['sha256']) for r in records)),
        hints=sum(bool(r['hint']) for r in records),dynamic_members=sum(bool(r.get('dynamic_code_calls')) for r in records),
        languages=dict(Counter(r['language'] for r in records)),errors=errors,
        world_cells_read=0,target_imports=0,target_executions=0,semantic_closure=False)
    (a.out/'CEAROI_PHYS_LOG_lake-wrapper-templates_v1.json').write_text(json.dumps(dict(summary=summary,groups=sorted(index,key=lambda r:(-r['count'],r['template']))),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)


if __name__=='__main__': dispatch(main)
