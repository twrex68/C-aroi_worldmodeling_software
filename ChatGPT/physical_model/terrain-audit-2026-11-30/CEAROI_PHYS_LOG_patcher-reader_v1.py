"""Source-only maker inspection. No patcher/terrain import, compile or execution."""
import ast
import copy
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

BASE = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au121')
MAKER = re.compile(r'^make_(plains.*|mountain_lem.*|mountain_interiors.*)\.py$')
TARGET = re.compile(r'^l3_(plains_stage|mountain_lem|mountain_interiors)_v\d+.*\.py$')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    makers = {}
    targets = {}
    for filename in ('code_r1/out/CEAROI_PHYS_LOG_code-version-coverage_v1.jsonl',
                     'code_r3/out/CEAROI_PHYS_LOG_expanded-source-map_v1.jsonl'):
        for line in (BASE/filename).read_text(encoding='utf-8-sig').splitlines():
            row = json.loads(line)
            p = Path(row['path'])
            if TARGET.match(p.name):
                raw = p.read_bytes()
                assert sha(raw) == row['sha256'], str(p)
                targets.setdefault(sha(raw), dict(path=str(p), raw=raw))
    hints = list(csv.DictReader((BASE/'code_r2/out/CEAROI_PHYS_LOG_hint-identity-map_v1.csv').open(encoding='utf-8-sig')))
    for row in hints:
        p = Path(row['path'])
        if MAKER.match(p.name):
            makers[str(p)] = 'hint_identity'
    for p in (a.root/'v3_new_world/modeling/scripts/_s12_patchers').glob('*.py'):
        if MAKER.match(p.name):
            makers.setdefault(str(p), 'current_directory')
    manifest, errors, aliases, retained = [], [], [], {}
    payload_count = elided = 0
    with (a.out/'CEAROI_PHYS_LOG_patcher-transform-view_v1.txt').open('w', encoding='utf-8') as view:
        for name, origin in sorted(makers.items()):
            p = Path(name)
            try:
                raw = p.read_bytes()
                identity = sha(raw)
                if identity in retained:
                    aliases.append(dict(path=name, sha256=identity, exact_alias=retained[identity]))
                    continue
                text = raw.decode('utf-8-sig')
                original = ast.parse(text, filename=name)
                tree = copy.deepcopy(original)
                payloads, replacement_values = [], {}
                for node in ast.walk(tree):
                    if not isinstance(node, ast.Constant) or not isinstance(node.value, (str, bytes)) or len(node.value) < 400:
                        continue
                    value = node.value
                    encoded = value.encode('utf-8') if isinstance(value, str) else value
                    payload_count += 1
                    matches = []
                    for digest, target in targets.items():
                        first = target['raw'].find(encoded)
                        if first >= 0:
                            matches.append(dict(path=target['path'], sha256=digest, byte_offset=first))
                    record = dict(line=node.lineno, end=node.end_lineno, kind=type(value).__name__,
                                  length=len(encoded), sha256=sha(encoded), exact_target_matches=matches,
                                  elided=bool(matches))
                    if matches:
                        marker = '__EXACT_TARGET_LITERAL_'+str(len(payloads))+'_'+record['sha256']+'__'
                        replacement_values[marker] = value
                        node.value = marker
                        elided += 1
                    payloads.append(record)
                # Ensure elision changes only the explicitly mapped constants.
                restored = copy.deepcopy(tree)
                for node in ast.walk(restored):
                    if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in replacement_values:
                        node.value = replacement_values[node.value]
                assert ast.dump(restored, include_attributes=False) == ast.dump(original, include_attributes=False)
                transformed = ast.unparse(tree)
                view.write('\nSOURCE '+name+'\nSHA256 '+identity+'\n')
                view.write('LITERAL_MAP '+json.dumps(payloads, ensure_ascii=False)+'\n')
                view.write(transformed+'\n')
                record = dict(path=name, sha256=identity, bytes=len(raw), lines=len(text.splitlines()),
                              origin=origin, payloads=payloads, source_operations_preserved=True,
                              restored_ast_equal=True, semantic_review='PENDING_HUMAN_READING',
                              execution='NEVER_IMPORTED_OR_EXECUTED')
                manifest.append(record)
                retained[identity] = name
            except (OSError, UnicodeError, SyntaxError, AssertionError) as exc:
                errors.append(dict(path=name, error=str(exc)))
    with (a.out/'CEAROI_PHYS_LOG_patcher-literal-map_v1.jsonl').open('w', encoding='utf-8') as out:
        for row in manifest:
            out.write(json.dumps(row, ensure_ascii=False)+'\n')
    summary = dict(schema='source-only-patcher-view-v1', candidate_paths=len(makers),
                   unique_maker_identities=len(manifest), exact_aliases=aliases, target_identities=len(targets),
                   long_literals=payload_count, exact_match_elisions=elided, errors=errors,
                   semantic_review='PENDING_HUMAN_READING', terrain_decoded=False,
                   meaning='Only exact byte substrings in separately reviewed target sources are elided. All operations and unmatched literals retained. No patcher executed.')
    (a.out/'CEAROI_PHYS_LOG_patcher-view-summary_v1.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in summary.items() if k != 'exact_aliases'}), flush=True)


if __name__ == '__main__':
    dispatch(main)
