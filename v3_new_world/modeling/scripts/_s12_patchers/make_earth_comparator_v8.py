"""Permit bounded delivery mosaics without changing geographic-example limits."""
from pathlib import Path
import ast, hashlib
root = Path(__file__).resolve().parents[1]
raw = (root / 'c1_dem_anchors_v7.py').read_bytes()
assert hashlib.sha256(raw).hexdigest() == 'a9e51b056ea120cc70389e962b232c0a8b2b899877004dbf8b3bf8fb55638647'
s = raw.decode('utf-8').replace('\r\n', '\n')
old = '_need(1<=len(declared)<=40 and '
new = '_need(1<=len(declared)<=128 and '
assert s.count(old) == 1
s = s.replace(old, new, 1)
functions = lambda text: {n.name: ast.dump(n) for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
before, after = functions(raw.decode('utf-8')), functions(s)
assert all(after[k] == v for k, v in before.items() if k != 'projected_source_grid')
assert functions(s.replace(new, old, 1)) == before
out = root / 'c1_dem_anchors_v8.py'
assert not out.exists()
out.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(out.read_bytes()).hexdigest())
