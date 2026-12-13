"""Inventory remaining exact shell bodies across all captured aliases, without executing them."""
import csv
import hashlib
import json
from pathlib import Path

from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared


def main(a):
    assert declared.record()['declaration']['no_world_region']
    audit = Path(__file__).parent
    shared = audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv'
    with shared.open(encoding='utf-8-sig', newline='') as f:
        known = {r['sha256'] for r in csv.DictReader(f)
                 if r['semantic_review'] not in {'EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW',
                    'THIN_DISPATCH_BODY_REVIEW', 'EXACT_THIN_DISPATCH_BODY_REVIEW'}}
    core = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au122/coreclose_r1/out/CEAROI_PHYS_LOG_core-script-source-coverage_v1.json')
    known.update(r['sha256'] for r in json.loads(core.read_text(encoding='utf-8'))['records'])
    inventory = Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/broadfamilies_r1/out/CEAROI_PHYS_LOG_broader-source-role-inventory_v1.jsonl')
    selected = []
    for line in inventory.read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        aliases = [p for p in row['aliases'] if Path(p).suffix.lower() in {'.ps1', '.sh', '.bat', '.cmd'}]
        if aliases and row['sha256'] not in known:
            selected.append(dict(sha256=row['sha256'], path=row.get('path'), bytes=row.get('bytes'),
                                 aliases=row['aliases'], shell_aliases=aliases))
    result = dict(scope='All captured shell aliases without complete-body proof; directory does not infer role.',
                  selected=selected, identities=len(selected),
                  bytes=sum(r['bytes'] or 0 for r in selected),
                  shared_sha256=hashlib.sha256(shared.read_bytes()).hexdigest(),
                  source_inventory_sha256=hashlib.sha256(inventory.read_bytes()).hexdigest(),
                  target_imports=0, target_executions=0, world_cells_read=0, semantic_promotions=0)
    (a.out / 'CEAROI_PHYS_LOG_shell-source-scope_v1.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('identities', 'bytes', 'shared_sha256')}))


if __name__ == '__main__':
    dispatch(main)
