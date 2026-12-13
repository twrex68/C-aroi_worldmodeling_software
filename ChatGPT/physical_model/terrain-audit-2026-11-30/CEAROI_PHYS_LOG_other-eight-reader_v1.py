"""Capture eight assigned source bodies, comparing known historical height baselines only."""
import ast, csv, difflib, hashlib, json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch


def operative(text):
    tree = ast.parse(text)
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:]
    return ast.unparse(tree)


def main(a):
    assert declared.record()['declaration']['no_world_region']
    records = json.loads(Path('F:/LP-terrain/ChatGPT/world_model/evidence/au120/othersource_r1/out/CEAROI_PHYS_LOG_other-source-index_v1.json').read_text(encoding='utf-8-sig'))['records']
    audit = Path(__file__).parent
    known = {r['sha256']: r for r in csv.DictReader((audit / 'CEAROI_PHYS_LOG_code-coverage-map_v1.csv').open(encoding='utf-8-sig'))}
    out = []
    with (a.out / 'CEAROI_PHYS_LOG_other-eight-operative-view_v1.txt').open('w', encoding='utf-8') as f:
        for i in (34,38,41,57,59,74,120,129):
            r = dict(records[i]); p = Path(r['path']); raw = p.read_bytes()
            assert hashlib.sha256(raw).hexdigest() == r['sha256']
            text = operative(raw.decode('utf-8-sig'))
            r.update(index=i, status='PENDING_BODY_OR_EXACT_DELTA_READING')
            f.write('\n### ' + json.dumps(r, ensure_ascii=False) + '\n')
            if i in (34,59,74):
                base = a.root / 'v3_new_world/modeling/scripts' / p.name
                braw = base.read_bytes(); bsha = hashlib.sha256(braw).hexdigest()
                assert bsha in known, str(base)
                r.update(compared_to=str(base), compared_sha256=bsha)
                f.write('EXACT_REVIEWED_BASELINE ' + str(base) + ' ' + bsha + '\n')
                f.write('\n'.join(difflib.unified_diff(operative(braw.decode('utf-8-sig')).splitlines(), text.splitlines(), fromfile=str(base), tofile=str(p), n=3, lineterm='')) + '\n')
            else:
                f.write(text + '\n')
            out.append(r)
    (a.out / 'CEAROI_PHYS_LOG_other-eight-source-map_v1.json').write_text(json.dumps(dict(records=out, audited_sources_executed=False, world_cells_read=False), indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(json.dumps(dict(source_count=len(out), world_cells_read=False)))


if __name__ == '__main__':
    dispatch(main)
