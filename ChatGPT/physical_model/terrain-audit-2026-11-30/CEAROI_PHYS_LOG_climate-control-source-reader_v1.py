"""Capture a finite historical climate/physics-control source complement."""
import csv
import difflib
import hashlib
import json
from pathlib import Path
import re

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


NAMES = {*(f'c1_climate_stage_freeze_v{i}.py' for i in range(1, 7)),
         'l45_ebm.py', 'l45_ebm_figure.py', 'l45b_temp2d.py', 'l45c_temp2d.py',
         'c1_physics_mask_v1.py', 'c1_warming_screen_v1.py'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main(a):
    assert declared.record()['declaration']['no_world_region']
    folder = Path(__file__).parent
    shared = folder / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    policy = json.loads((folder / 'CEAROI_PHYS_LOG_source-review-states_v1.json').read_text(encoding='utf-8'))
    shared_raw = shared.read_bytes()
    assert sha(shared_raw) == '66485789bab604928dc8cc236d7ca73d9242b439e5c2e053336358f85de3f3bd'
    with shared.open(encoding='utf-8-sig', newline='') as stream:
        covered = {r['sha256'] for r in csv.DictReader(stream)
                   if r['semantic_review'] in policy['full_body_aliases']}
    source = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl')
    selected = []
    with source.open(encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            matching = []
            for alias in row['aliases']:
                normalized = re.sub(r'^PROJECT:\.claude/worktrees/[^/]+/', 'PROJECT:', alias.replace('\\', '/'))
                if normalized.startswith('PROJECT:v3_new_world/modeling/scripts/'):
                    suffix = normalized.removeprefix('PROJECT:v3_new_world/modeling/scripts/')
                    if suffix in NAMES:
                        matching.append(alias)
            if matching and row['sha256'] not in covered:
                selected.append(dict(path=row['path'], sha256=row['sha256'], bytes=row['bytes'],
                                     names=sorted({x.rsplit('/', 1)[-1] for x in matching}),
                                     aliases=row['aliases'], matching_aliases=matching))
    assert selected, 'empty_exact_complement'
    roster = dict(shared_sha256=sha(shared_raw), identity_count=len(selected), records=selected,
                  semantic_review_complete=False, target_imports=0, target_executions=0)
    (a.out / 'CEAROI_PHYS_LOG_climate-control-source-roster_v1.json').write_text(
        json.dumps(roster, indent=2) + '\n', encoding='utf-8')
    groups = {}
    for row in selected:
        groups.setdefault(re.sub(r'_v\d+$', '', Path(row['names'][0]).stem), []).append(row)
    captures = []
    for family, rows in sorted(groups.items()):
        previous = None
        dest = a.out / ('CEAROI_PHYS_LOG_climate-control-' + family.replace('_', '-') + '_v1.txt')
        with dest.open('w', encoding='utf-8') as stream:
            for row in sorted(rows, key=lambda x: (int(re.search(r'_v(\d+)', x['names'][0]).group(1))
                                                  if re.search(r'_v(\d+)', x['names'][0]) else 0, x['sha256'])):
                raw = Path(row['path']).read_bytes()
                assert sha(raw) == row['sha256'] and len(raw) == row['bytes']
                body = raw.decode('utf-8-sig').splitlines()
                stream.write('\nSOURCE_PATH ' + row['path'] + '\nSHA256 ' + row['sha256'] + '\n')
                if previous is None:
                    stream.write('COMPLETE_LITERAL_BASELINE\n' + '\n'.join(body) + '\n')
                else:
                    stream.write('COMPLETE_LITERAL_DELTA\n' + '\n'.join(
                        difflib.unified_diff(previous, body, n=3, lineterm='')) + '\n')
                captures.append(dict(**row, family=family, capture=str(dest),
                                     state='CAPTURED_NOT_SEMANTICALLY_READ'))
                previous = body
    (a.out / 'CEAROI_PHYS_LOG_climate-control-source-capture_v1.json').write_text(
        json.dumps(dict(records=captures, target_imports=0, target_executions=0,
                        semantic_review_complete=False), indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(identities=len(selected), families=len(groups),
                          bytes=sum(r['bytes'] for r in selected))))


if __name__ == '__main__':
    dispatch(main)
