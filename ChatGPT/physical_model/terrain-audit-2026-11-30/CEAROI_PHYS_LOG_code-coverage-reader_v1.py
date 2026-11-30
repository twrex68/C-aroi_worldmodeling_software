"""Index exact source identities and expose version deltas, never execute models."""
import ast
import collections
import csv
import difflib
import hashlib
import io
import json
import re
import tokenize
from pathlib import Path

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


FAMILIES = ('l3_plains_stage', 'l3_mountain_lem', 'l3_uplift_field',
            'l3_source_support', 'l3_drainage_integrity', 'l3_seam_grade',
            'l3_mountain_interiors', 'l3_glacial', 'cearoi_erosion',
            'c1_bathymetry_stageb', 'l3_rift_authored', 'l3_rift_organic')
VERSION = re.compile(r'^(.*)_v([0-9]+)(.*)\.py$')


class DropDocstrings(ast.NodeTransformer):
    def visit_Module(self, node):
        return self.clean(node)

    def visit_FunctionDef(self, node):
        return self.clean(node)

    def visit_AsyncFunctionDef(self, node):
        return self.clean(node)

    def visit_ClassDef(self, node):
        return self.clean(node)

    def clean(self, node):
        self.generic_visit(node)
        if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
            node.body = node.body[1:]
        return node


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    scripts = a.root/'v3_new_world/modeling/scripts'
    current = a.root/'ChatGPT/world_model'
    target_paths = []
    for path in scripts.glob('*.py'):
        match = VERSION.match(path.name)
        if match and match[1] in FAMILIES:
            target_paths.append((match[1], int(match[2]), match[3], path))
    target_paths += [('CURRENT:'+path.stem, 0, '', path) for path in current.glob('*.py')]
    target_paths.sort(key=lambda item: (item[0], item[1], item[2]))
    records, function_groups, previous = [], {}, {}
    family_counts = collections.Counter()
    identities = collections.defaultdict(list)
    version_file = a.out/'CEAROI_PHYS_LOG_code-version-coverage_v1.jsonl'
    delta_file = a.out/'CEAROI_PHYS_LOG_code-version-deltas_v1.txt'
    function_file = a.out/'CEAROI_PHYS_LOG_code-function-bodies_v1.jsonl'
    with version_file.open('w', encoding='utf-8') as manifest, delta_file.open('w', encoding='utf-8') as deltas, function_file.open('w', encoding='utf-8') as bodies:
        for family, version, variant, path in target_paths:
            raw = path.read_bytes()
            encoding, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
            text = raw.decode(encoding)
            record = dict(family=family, version=version, variant=variant,
                          path=str(path), sha256=digest(raw), bytes=len(raw),
                          semantic_review='PENDING_HUMAN_READING',
                          execution_status='NOT_INFERRED_FROM_SOURCE',
                          lines=len(text.splitlines()))
            identities[record['sha256']].append(str(path))
            family_counts[family] += 1
            try:
                tree = ast.parse(text)
                record['claim_not_verified'] = (ast.get_docstring(tree) or '')[:1600]
                tree = DropDocstrings().visit(tree)
                normalized = ast.unparse(tree)
                record['ast_sha256'] = digest(ast.dump(tree, include_attributes=False).encode())
                record['imports'] = sorted({n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module})
                record['version_literals'] = sorted({n.value for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value)<180 and re.search(r'\b(?:g9_|l[0-8]_|rf1|[A-Za-z]+_v[0-9])|\.(?:npy|npz|tif|json)$', n.value)})
                funcs = {}
                for node in tree.body:
                    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                        continue
                    body = ast.unparse(node)
                    hashed = digest(ast.dump(node, include_attributes=False).encode())
                    funcs[node.name] = dict(ast_sha256=hashed, line=node.lineno, end=node.end_lineno,
                                           source_sha256=digest(ast.get_source_segment(text, node).encode()))
                    if hashed not in function_groups:
                        function_groups[hashed] = dict(name=node.name, path=str(path), line=node.lineno, end=node.end_lineno)
                        bodies.write(json.dumps(dict(ast_sha256=hashed, **function_groups[hashed], normalized_body=body), ensure_ascii=False)+'\n')
                record['functions'] = funcs
                old = previous.get(family)
                if old is not None:
                    record['previous_path'] = old['path']
                    record['previous_sha256'] = old['sha256']
                    record['changed_functions'] = sorted(key for key, value in funcs.items() if key not in old['functions'] or value['ast_sha256'] != old['functions'][key]['ast_sha256'])
                    record['removed_functions'] = sorted(set(old['functions'])-set(funcs))
                    diff = list(difflib.unified_diff(old['normalized'].splitlines(), normalized.splitlines(),
                                                   fromfile=old['path'], tofile=str(path), n=3, lineterm=''))
                    record['normalized_delta_lines'] = len(diff)
                    deltas.write('\n'.join(diff)+'\n\n')
                else:
                    record['changed_functions'] = sorted(funcs)
                    record['removed_functions'] = []
                    record['normalized_delta_lines'] = None
                previous[family] = dict(path=str(path), sha256=record['sha256'], functions=funcs, normalized=normalized)
            except Exception as exc:
                record['parse_error'] = type(exc).__name__+': '+str(exc)
            records.append(record)
            manifest.write(json.dumps(record, ensure_ascii=False)+'\n')
    catalog_pointer = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/INVENTORY_CURRENT.json')
    catalog = json.loads(catalog_pointer.read_text(encoding='utf-8-sig'))
    source_csv = Path(catalog['directory'])/'CEAROI_PHYS_LOG_file-inventory_v1.csv'
    alias_counts = collections.Counter()
    terrain_identities = set()
    all_code = 0
    alias_file = a.out/'CEAROI_PHYS_LOG_code-source-aliases_v1.csv'
    with source_csv.open(encoding='utf-8', newline='') as source, alias_file.open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=['root','path','sha256','matches_target_identity','terrain_hint','semantic_status'])
        writer.writeheader()
        for row in csv.DictReader(source):
            if row['kind'] != 'code':
                continue
            all_code += 1
            if row['terrain_hint'].lower() == 'true':
                terrain_identities.add(row['sha256'])
            matched = row['sha256'] in identities
            if matched:
                alias_counts[row['sha256']] += 1
            writer.writerow(dict(root=row['root'], path=row['path'], sha256=row['sha256'],
                                 matches_target_identity=matched, terrain_hint=row['terrain_hint'],
                                 semantic_status='EXACT_TARGET_ALIAS_NOT_EXECUTION_PROOF' if matched else 'ANCILLARY_OR_PENDING_SEMANTIC_REVIEW'))
    summary = dict(target_sources=len(records), exact_target_identities=len(identities),
                   unique_normalized_function_bodies=len(function_groups), family_counts=dict(family_counts),
                   all_catalog_code_paths=all_code, terrain_hint_unique_identities=len(terrain_identities),
                   target_alias_paths=sum(alias_counts.values()), catalog=str(source_csv),
                   all_deltas_require_human_review=True, world_cells_read=False, terrain_generated=False)
    (a.out/'CEAROI_PHYS_LOG_code-coverage-summary_v1.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    dispatch(main)
