"""Locate other captured code languages, excluding the separately assigned shell scope."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    shared = audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig', newline='') as f:
        known = {r['sha256'] for r in csv.DictReader(f)}
    assigned_path = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/shellscope_r1/out/CEAROI_PHYS_LOG_shell-source-scope_v1.json')
    assigned = {r['sha256'] for r in json.loads(assigned_path.read_text(encoding='utf-8'))['selected']}
    inventory = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl')
    selected = []
    extensions = Counter()
    for line in inventory.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        suffixes = {Path(alias).suffix.lower() for alias in row['aliases']}
        if '.py' in suffixes or row['sha256'] in known or row['sha256'] in assigned:
            continue
        selected.append(dict(sha256=row['sha256'], path=row.get('path'), bytes=row.get('bytes'),
                             suffixes=sorted(suffixes), aliases=row['aliases']))
        extensions.update(suffixes)
    result = dict(scope='Other exact non-Python code identities from original code-extension capture, excluding separately assigned401shell hashes.',
                  identities=len(selected), bytes=sum(r['bytes'] or 0 for r in selected),
                  selected=selected, suffix_presence=dict(extensions),
                  full_and_limited_prior_states_excluded=True,
                  separate_limited_state_debt='Existing59 typed-literal proofs remain limited; excluded from this fresh-identity selector only.',
                  assigned_shell_scope_sha256=hashlib.sha256(assigned_path.read_bytes()).hexdigest(),
                  shared_sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),
                  semantic_promotions=0, target_imports=0, target_executions=0, world_cells_read=0)
    (a.out / 'CEAROI_PHYS_LOG_nonpython-source-scope_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('identities', 'bytes', 'suffix_presence')}))


if __name__ == '__main__':
    dispatch(main)
