"""Test one exhaustive literal-only local body form; never infer model validity."""
import ast
import hashlib
import json
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE=Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120')


def literal(node,known):
    if isinstance(node,ast.Constant):return True
    if isinstance(node,ast.Name):return node.id in known
    if isinstance(node,(ast.List,ast.Tuple,ast.Set)):return all(literal(x,known) for x in node.elts)
    if isinstance(node,ast.Dict):return all(k is not None and literal(k,known) and literal(v,known) for k,v in zip(node.keys,node.values))
    if isinstance(node,ast.UnaryOp) and isinstance(node.op,(ast.UAdd,ast.USub)):
        return isinstance(node.operand,ast.Constant) and isinstance(node.operand.value,(int,float,complex)) and not isinstance(node.operand.value,bool)
    return False


def classify(tree):
    known=set();assignments=[];imports=[]
    for node in tree.body:
        if isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str):continue
        if isinstance(node,ast.Import):
            imports.extend(x.name for x in node.names);known.difference_update(x.asname or x.name.split('.')[0] for x in node.names);continue
        if isinstance(node,ast.ImportFrom) and all(x.name!='*' for x in node.names):
            imports.append(node.module or '');known.difference_update(x.asname or x.name for x in node.names);continue
        if isinstance(node,ast.Assign) and all(isinstance(t,ast.Name) for t in node.targets) and literal(node.value,known):
            assignments.append(dict(line=node.lineno,targets=[t.id for t in node.targets],literal_expression=ast.unparse(node.value)))
            known.update(t.id for t in node.targets);continue
        return None
    return dict(imports=imports,assignments=assignments,
        local_body_form='ONLY_IMPORTS_DOCSTRINGS_NAME_ASSIGNMENTS_OF_LITERALS_CONTAINERS_AND_PREVIOUS_LITERAL_NAMES',
        omitted_forms='No calls, loops, comprehensions, branches, functions/classes, binary/boolean arithmetic, attribute/subscript mutation, decorators or dynamic execution admitted',
        limitation='Only local syntax shape is proved. Imported module side effects, numeric control meaning/currentness, consumers and physical validity remain unreviewed.')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    source=BASE/'broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl'
    rows=[json.loads(line) for line in source.read_text(encoding='utf-8').splitlines()]
    out=[];attempted=0;errors=[]
    for r in rows:
        if r['reading_scope']!='OUTSIDE_NAMED_LAKE_AND_HINT' or r['current_exact_body_reviewed'] or r.get('functions') or r['dependency_origin_aliases']:continue
        attempted+=1;p=Path(r['path']) if r.get('path') else None
        if p is None or p.suffix!='.py':continue
        try:
            raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha256'];tree=ast.parse(raw.decode('utf-8-sig'))
        except (OSError,AssertionError,UnicodeError,SyntaxError) as exc:errors.append(dict(sha256=r['sha256'],error=type(exc).__name__));continue
        proof=classify(tree)
        if proof:
            out.append(dict(path=str(p),sha256=r['sha256'],directory_bucket=r['directory_bucket'],
                state='STRICT_LITERAL_LOCAL_FORM_RECORDED_NOT_BODY_SEMANTIC_CLOSURE',form=proof,
                semantic_review='UNESTABLISHED',scientific_control_meaning='NOT_INFERRED',world_cells_read=0))
    with (a.out/'CEAROI_PHYS_LOG_broader-literal-form-candidates_v1.jsonl').open('w',encoding='utf-8') as f:
        for row in out:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    result=dict(candidates_tested=attempted,strict_local_literal_forms=len(out),source_errors=errors,
        semantic_body_promotions=0,proof_review_status='EXHAUSTIVE_FORM_AVAILABLE_FOR_REVIEW; NOT_AN_ALLOWED_CALL_ALLOWLIST',
        world_cells_read=0,target_imports=0,target_executions=0)
    (a.out/'CEAROI_PHYS_LOG_broader-literal-form-summary_v1.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':dispatch(main)
