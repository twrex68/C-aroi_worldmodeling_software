"""Bounded source-only capture for exact pending numerical imports, never imports targets."""
import ast, csv, difflib, hashlib, json
from pathlib import Path
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def operative(raw):
    tree = ast.parse(raw.decode('utf-8-sig'))
    for n in ast.walk(tree):
        if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:]
    return ast.unparse(tree)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    paths = [('v3_new_world/modeling/scripts/cearoi_route_v4.py', 'd05a9d7f9693858ad1457385dc8ae3635e980891d9606536454a03d312df98dd'), ('ChatGPT/world_model/evidence/tf111/growth.py','58dfff88a357cfa6b616416d82e2bc810522a374ef76961c4050f65bd572856e'),('ChatGPT/world_model/evidence/tf111/continuous.py','f0733c831b5d55631eb369cd41ef786bd7dfeee203aeb6aeef09fefbe6edd6a7')]
    for v,h in [(35,'982d5372dc372ee69b7e6f644e764a1ff289db4c0958b929724b049b490f3b45'),(34,'775b3bd545633ba1fd4e5c44023ae01937192b4c8b87c218c51b2f573f38dff5'),(33,'90843d0ea2a1d8c394f0baa10dea8bfa49e17440a18afa1e5ef2dec62125c7a7')]: paths.append((f'v3_new_world/modeling/scripts/_scratch/earth_source_inspection_20261031_v{v}.py',h))
    for v,h in [(33,'28493eb3da59afdabe4c109a227bc8491f5e0e746bde735fcc96648d02efa276'),(34,'3de224449b90f4585ff6f8ca72d50b399fdc786f966890969c0bc58022e3a250'),(35,'106caa982105543e4ade25cb1ebe413232b2dcc8a4a46d258a14a368d836715b')]: paths.append((f'v3_new_world/modeling/scripts/_s12_patchers/make_earth_source_inspection_v{v}.py',h))
    out=[]; previous_inspector=None
    with (a.out/'CEAROI_PHYS_LOG_helper-operative-view_v1.txt').open('w',encoding='utf-8') as f:
        for rel,h in paths:
            p=a.root/rel; raw=p.read_bytes(); assert hashlib.sha256(raw).hexdigest()==h,str(p)
            text=operative(raw); r=dict(path=str(p),sha256=h,bytes=len(raw),state='PENDING_ACTUAL_BODY_REVIEW',imports=[ast.unparse(n) for n in ast.walk(ast.parse(raw.decode('utf-8-sig'))) if isinstance(n,(ast.Import,ast.ImportFrom))])
            f.write('\n### '+json.dumps(r,ensure_ascii=False)+'\n')
            if '_scratch/earth_source_inspection' in rel and previous_inspector:
                r.update(compared_to=previous_inspector[0]['path'],compared_sha256=previous_inspector[0]['sha256'])
                f.write('\n'.join(difflib.unified_diff(previous_inspector[1].splitlines(),text.splitlines(),n=3,lineterm=''))+'\n')
            elif 'cearoi_route_v4' in rel:
                old=Path('C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/hydrology_terrain_polish_20260925/package_provenance_v1/source_snapshot/v3_new_world/modeling/scripts/cearoi_route_v3.py')
                b=old.read_bytes(); assert hashlib.sha256(b).hexdigest()=='3c19092c8979d8af68b88eebd6d768402dac5511983f9112e0d85ff48fa6434b'
                r.update(compared_to=str(old),compared_sha256=hashlib.sha256(b).hexdigest())
                f.write('\n'.join(difflib.unified_diff(operative(b).splitlines(),text.splitlines(),n=3,lineterm=''))+'\n')
            else: f.write(text+'\n')
            if '_scratch/earth_source_inspection' in rel: previous_inspector=(r,text)
            out.append(r)
    (a.out/'CEAROI_PHYS_LOG_helper-source-map_v1.json').write_text(json.dumps(dict(records=out,targets_executed=False,world_arrays_read=False),indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps(dict(sources=len(out),targets_executed=False)))
if __name__=='__main__': dispatch(main)
