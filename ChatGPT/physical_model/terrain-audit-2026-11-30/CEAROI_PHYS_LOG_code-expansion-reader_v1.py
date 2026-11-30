"""Source-only expansion of historical approach coverage. No target imports."""
import ast
import csv
import difflib
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121')
FAMILIES = {'c1_s12_medium_chain', 's13_complete', 'l3_districts', 'l3_carve_windows', 'cearoi_carve_families', 'cearoi_hydro', 'l3_heights', 'l3_heights_refine', 'l3_rep_ilot', 'l3_repilot'}
RX = re.compile(r'^(.*)_v(\d+)(.*)\.py$')

def norm(text):
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
            node.body = node.body[1:]
    return tree, ast.unparse(tree)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    prior = [json.loads(s) for s in (BASE/'code_r1/out/CEAROI_PHYS_LOG_code-version-coverage_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    selected = {r['sha256'] for r in prior}
    hints = list(csv.DictReader((BASE/'code_r2/out/CEAROI_PHYS_LOG_hint-identity-map_v1.csv').open(encoding='utf-8')))
    paths = {}
    scripts = a.root/'v3_new_world/modeling/scripts'
    for p in scripts.glob('*.py'):
        m = RX.match(p.name)
        if m and m[1] in FAMILIES:
            paths[str(p)] = (m[1], int(m[2]), m[3], 'direct_additional_family')
    for r in hints:
        if r['sha256'] in selected:
            continue
        p = Path(r['path'])
        m = RX.match(p.name)
        if m and m[1] in {x['family'] for x in prior if not x['family'].startswith('CURRENT:')}:
            paths[str(p)] = (m[1], int(m[2]), m[3], 'archived_or_named_variant')
    old = {}
    for r in prior:
        old[r['family'], r['version']] = r
    counts = Counter(); manifest = []
    with (a.out/'CEAROI_PHYS_LOG_expanded-deltas_v1.txt').open('w', encoding='utf-8') as d:
        for path, (family, version, variant, role) in sorted(paths.items(), key=lambda t:(t[1][0],t[1][1],t[1][2],t[0])):
            p=Path(path); raw=p.read_bytes(); text=raw.decode('utf-8-sig'); sha=hashlib.sha256(raw).hexdigest()
            tree, normalized=norm(text)
            r=dict(family=family,version=version,variant=variant,role=role,path=path,sha256=sha,lines=len(text.splitlines()),ast_sha256=hashlib.sha256(ast.dump(tree,include_attributes=False).encode()).hexdigest(),source_review='PENDING_HUMAN_READING',execution='NOT_INFERRED')
            r['functions']=[dict(name=n.name,line=n.lineno,end=n.end_lineno,ast_sha256=hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest()) for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
            baseline = old.get((family, version)) if role=='archived_or_named_variant' else old.get((family,version-1))
            if baseline is None and role=='archived_or_named_variant':
                lower=[(k[1],v) for k,v in old.items() if k[0]==family and k[1]<version]
                baseline=max(lower,key=lambda t:t[0])[1] if lower else None
            d.write('\n### '+json.dumps(r,ensure_ascii=False)+'\n')
            if baseline:
                bp=Path(baseline['path']); _, bnorm=norm(bp.read_text(encoding='utf-8-sig'))
                d.write('\n'.join(difflib.unified_diff(bnorm.splitlines(),normalized.splitlines(),fromfile=str(bp),tofile=path,n=3,lineterm=''))+'\n')
                r['compared_to']=str(bp)
            else:
                d.write(normalized+'\n')
            old[family,version]=dict(path=path,sha256=sha)
            manifest.append(r); counts[family]+=1
    with (a.out/'CEAROI_PHYS_LOG_expanded-source-map_v1.jsonl').open('w',encoding='utf-8') as f:
        for r in manifest:f.write(json.dumps(r,ensure_ascii=False)+'\n')
    families=Counter()
    with (a.out/'CEAROI_PHYS_LOG_remaining-hint-roster_v1.csv').open('w',encoding='utf-8',newline='') as f:
        cols=['family','path','sha256','category','functions','imports','expanded_roster']
        w=csv.DictWriter(f,fieldnames=cols);w.writeheader()
        for r in hints:
            if r['sha256'] in selected:continue
            p=Path(r['path']);m=RX.match(p.name);family=m[1] if m else p.stem
            families[family]+=1
            w.writerow(dict(family=family,path=str(p),sha256=r['sha256'],category=r['category_heuristic_not_semantic'],functions=r['functions'],imports=r['imports'],expanded_roster=str(p) in paths))
    summary=dict(files=len(manifest),family_counts=dict(counts),remaining_hint_family_counts=dict(families),world_cells_read=False,terrain_generated=False)
    (a.out/'CEAROI_PHYS_LOG_expansion-summary_v1.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)

if __name__=='__main__':dispatch(main)
