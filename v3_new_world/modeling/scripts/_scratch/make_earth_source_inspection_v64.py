"""Add an opt-in qualification contact; preserve all v63 default-path code."""
from pathlib import Path
import ast, hashlib, json
p=Path(__file__).parent;source=p/'earth_source_inspection_20261031_v63.py';target=p/'earth_source_inspection_20261031_v64.py'
raw=source.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n'
marker=b'import cearoi_render_v2 as RD'+nl
addition=('\n# Opt-in only; historical paths remain byte-for-byte below.\nif "--qualification-bank" in sys.argv:\n    from qualification_bank_20261110 import main as qualification_main\n    qualification_main()\n    raise SystemExit(0)\n').encode().replace(b'\n',nl)
assert raw.count(marker)==1
updated=raw.replace(marker,marker+addition)
with target.open('xb') as f:f.write(updated)
assert updated.replace(marker+addition,marker)==raw
before=ast.parse(raw);after=ast.parse(updated)
oldfunc={n.name:ast.dump(n) for n in before.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
newfunc={n.name:ast.dump(n) for n in after.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
assert oldfunc==newfunc
proof=dict(source_sha256=hashlib.sha256(raw).hexdigest(),target_sha256=hashlib.sha256(updated).hexdigest(),null_path_byte_exact_after_removing_opt_in_dispatch=True,unchanged_definitions=len(oldfunc))
with (p/'earth_source_inspection_v64_null_proof.json').open('x') as f:json.dump(proof,f,indent=2)
