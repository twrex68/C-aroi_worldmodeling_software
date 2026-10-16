"""Inspect original pre-growth frame names referenced by the fitting suffix."""
import ast
import json
import symtable
import sys
from plan_carrand_native_assembly_v1 import ROOT, E, read, ref

if '--columns' in sys.argv:
    inventory=read(ref(E+'carrand_prepared_height_columns_plan_v1.json'))
    summary={}
    for row in inventory['regions']:
        for part,key in (('primary','zs'),('primary','ceil'),('secondary','zs_fit')):
            dtype=row['field_metadata'][part].get(key,{}).get('dtype','absent')
            summary.setdefault(key,{}).setdefault(dtype,[]).append(row['initial_region'])
    print(json.dumps(summary))
    raise SystemExit(0)

p = ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
source = p.read_text(encoding='utf-8')
tree = ast.parse(source)
main = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
prefix = [n for n in main.body if n.end_lineno < 2869]
suffix = [n for n in main.body if n.lineno >= 2869 and n.end_lineno <= 4103]
reads = {n.id for root in suffix for n in ast.walk(root) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
definitions = {}
for root in prefix:
    # Only original main scope, not local temporaries inside helper functions.
    stack=[root]
    while stack:
        n=stack.pop()
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            definitions.setdefault(n.name,[]).append([n.lineno,ast.unparse(n).splitlines()[0]])
            continue
        if isinstance(n,ast.Assign):
            names={x.id for t in n.targets for x in ast.walk(t) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}
            for name in names:
                if name in reads:
                    definitions.setdefault(name,[]).append([n.lineno,ast.unparse(n)[:360]])
        stack.extend(ast.iter_child_nodes(n))
print(json.dumps({k:v for k,v in sorted(definitions.items()) if k in reads},indent=2))
for region in (77,67,89):
    membership=read(ref(E+'carrand_native_assembly_plan_v1.json'))
    row=next(r for r in membership['regions'] if r['initial_region']==region)
    prep=read(row['preparation'])
    print(json.dumps(dict(region=region,preparation=row['preparation'],keys=sorted(prep),
        payloads=prep.get('payloads'),inputs=prep.get('inputs'),native_return=row.get('native_return'))))
