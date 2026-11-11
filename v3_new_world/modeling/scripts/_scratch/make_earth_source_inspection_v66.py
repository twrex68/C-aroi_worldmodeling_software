"""Publish the opt-in inspector with a style-safe inherited legacy caption.
Executed v64/v65 files stay local and immutable. Numerical behavior is unchanged.
"""
from pathlib import Path
import ast, hashlib, json
p=Path(__file__).parent;source=p/'earth_source_inspection_20261031_v63.py';raw=source.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n'
marker=b'import cearoi_render_v2 as RD'+nl
addition=('\n# Opt-in qualification only; no historical producer is launched by this mode.\nif "--qualification-bank" in sys.argv:\n    from qualification_masks_20261110 import main as qualification_main\n    qualification_main()\n    raise SystemExit(0)\n').encode().replace(b'\n',nl)
assert raw.count(marker)==1
legacy=chr(0x2014).encode();assert raw.count(legacy)==1
updated=raw.replace(marker,marker+addition).replace(legacy,b'-')
target=p/'earth_source_inspection_20261031_v66.py'
with target.open('xb') as f:f.write(updated)
assert updated.replace(marker+addition,marker)==raw.replace(legacy,b'-')
assert [ast.dump(n) for n in ast.parse(raw.replace(legacy,b'-')).body if isinstance(n,ast.FunctionDef)]==[ast.dump(n) for n in ast.parse(updated).body if isinstance(n,ast.FunctionDef)]
with (p/'earth_source_inspection_v66_null_proof.json').open('x') as f:json.dump(dict(source_sha256=hashlib.sha256(raw).hexdigest(),target_sha256=hashlib.sha256(updated).hexdigest(),historical_path_changes='One inherited legacy caption uses a plain hyphen. All numerical code and other default-path statements are unchanged.',qualification_mode='Same qualification_masks_20261110 module used by the executed v65.'),f,indent=2)
