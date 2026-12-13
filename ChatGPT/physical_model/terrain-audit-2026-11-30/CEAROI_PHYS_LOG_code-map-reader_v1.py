"""Organize source identities and reading debt without executing target code."""
import ast
import collections
import csv
import hashlib
import json
import re
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

EVIDENCE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121/code_r1/out')
ROOTS = {'PROJECT': Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding'), 'FSTORE': Path('F:/LP-terrain')}

def category(path):
    p = path.lower().replace('\\', '/')
    name = p.rsplit('/', 1)[-1]
    if '/tests/' in p or name.startswith('test_'):
        return 'tests_or_test_helpers'
    if '_patchers/' in p or name.startswith(('make_', 'patch_')):
        return 'patcher_or_builder_recipe'
    if any(k in name for k in ('render', 'plate', 'review', 'visual', 'hillshade')):
        return 'visualization_or_review'
    if any(k in name for k in ('verify', 'measure', 'audit', 'inventory', 'qualification', 'referee', 'reference', 'metrics', 'report', 'diagnos')):
        return 'verification_measurement_or_reference'
    if any(k in name for k in ('worker', 'owned', 'run_', 'launcher', 'runner', 'supervisor', 'checkpoint', 'retention', 'contract', 'obligation')):
        return 'orchestration_or_control'
    if any(k in name for k in ('terrain', 'erosion', 'landscape', 'mountain', 'plains', 'glacial', 'fjord', 'rift', 'bathym', 'uplift', 'carve', 'seam', 'channel', 'river', 'drain', 'hydro', 'lake', 'coast', 'landform', 'bed', 'sediment', 'flow', 'relief')):
        return 'possible_numerical_approach_REQUIRES_READING'
    return 'other_hint_REQUIRES_READING'

def reviewed(row):
    fam = row['family']
    if fam in ('cearoi_erosion', 'c1_bathymetry_stageb', 'l3_glacial', 'l3_rift_authored', 'l3_rift_organic', 'l3_source_support', 'l3_uplift_field'):
        return 'OPERATION_BASELINE_AND_TRANSITIONS_READ', 'Baseline plus numerical transition reading; imported dependencies and execution separate'
    if fam == 'l3_drainage_integrity':
        return 'OPERATION_TRANSITIONS_READ_BASELINE_PRIOR_SCOPED', 'v2-v17 transition reading including v11 profiles; prior scoped baseline review'
    if fam == 'l3_seam_grade':
        return 'TRANSITIONS_READ_BASELINE_PARTIAL', 'v2-v15 transitions read; original v1 helper/main coverage remains partial'
    if fam == 'l3_mountain_interiors':
        return 'TRANSITIONS_READ_BASELINE_PARTIAL', 'v3-v14 transitions read; original v2 baseline coverage remains partial'
    return 'PARTIAL_OR_PENDING_SEMANTIC_READING', 'Prior evidence reads selected bodies only; no family-wide completion claim'

def main(a):
    assert declared.record()['declaration']['no_world_region']
    rows = [json.loads(line) for line in (EVIDENCE/'CEAROI_PHYS_LOG_code-version-coverage_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    selected = {r['sha256']: r for r in rows}
    cols = ['family', 'version', 'path', 'sha256', 'ast_sha256', 'previous_sha256', 'functions', 'changed_functions', 'removed_functions', 'version_literals', 'semantic_review', 'coverage_basis', 'execution_identity_status']
    with (a.out/'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
        for row in rows:
            status, basis = reviewed(row)
            w.writerow(dict(family=row['family'], version=row['version'], path=row['path'], sha256=row['sha256'], ast_sha256=row.get('ast_sha256', ''), previous_sha256=row.get('previous_sha256', ''), functions=';'.join(row.get('functions', {})), changed_functions=';'.join(row['changed_functions']), removed_functions=';'.join(row['removed_functions']), version_literals=json.dumps(row.get('version_literals', []), ensure_ascii=False), semantic_review=status, coverage_basis=basis, execution_identity_status='NOT_INFERRED_FROM_SOURCE_USE_EXACT_RECEIPT'))
    groups = collections.defaultdict(list)
    with (EVIDENCE/'CEAROI_PHYS_LOG_code-source-aliases_v1.csv').open(encoding='utf-8', newline='') as f:
        for row in csv.DictReader(f):
            if row['terrain_hint'].lower() == 'true':
                groups[row['sha256']].append(row)
    counts = collections.Counter(); gaps = []
    fields = ['sha256', 'category_heuristic_not_semantic', 'path', 'alias_paths', 'selected_roster', 'bytes', 'functions', 'imports', 'header_claim_not_verified', 'error']
    with (a.out/'CEAROI_PHYS_LOG_hint-identity-map_v1.csv').open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for sha, aliases in sorted(groups.items()):
            def rank(r):
                p=r['path'].lower().replace('\\', '/')
                return (0 if '.claude/worktrees/obligations-registry/' in p and '/source_snapshot/' not in p else 1 if '/source_snapshot/' not in p else 2, len(p), p)
            chosen = sorted(aliases, key=rank)[0]
            path = ROOTS[chosen['root']]/chosen['path']
            cat = category(str(path)); counts[cat] += 1
            out = dict(sha256=sha, category_heuristic_not_semantic=cat, path=str(path), alias_paths=len(aliases), selected_roster=sha in selected, bytes='', functions='', imports='', header_claim_not_verified='', error='')
            try:
                raw=path.read_bytes()
                if hashlib.sha256(raw).hexdigest()!=sha: raise ValueError('Source changed since inventory')
                out['bytes']=len(raw)
                tree=ast.parse(raw.decode('utf-8-sig'))
                out['functions']=';'.join(n.name for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)))
                out['imports']=';'.join(sorted({n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module}|{x.name for n in ast.walk(tree) if isinstance(n,ast.Import) for x in n.names}))
                out['header_claim_not_verified']=(ast.get_docstring(tree) or '')[:1200]
            except Exception as exc:
                out['error']=type(exc).__name__+': '+str(exc); gaps.append(out)
            w.writerow(out)
    summary=dict(selected_sources=len(rows), hinted_unique_identities=len(groups), hinted_in_selected=sum(k in selected for k in groups), hinted_outside_selected=sum(k not in selected for k in groups), heuristic_categories=dict(counts), source_read_errors=gaps, source_imports_executed=False, world_cells_decoded=0)
    (a.out/'CEAROI_PHYS_LOG_code-map-summary_v1.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=False),flush=True)

if __name__=='__main__':
    dispatch(main)
