"""Extend only the opt-in qualification mode; keep the v63 default path exact."""
from pathlib import Path
import ast, hashlib, json
p=Path(__file__).parent;raw=(p/'earth_source_inspection_20261031_v64.py').read_bytes();old=b'from qualification_bank_20261110 import main as qualification_main';new=b'from qualification_masks_20261110 import main as qualification_main';assert raw.count(old)==1
updated=raw.replace(old,new);target=p/'earth_source_inspection_20261031_v65.py'
with target.open('xb') as f:f.write(updated)
assert updated.replace(new,old)==raw
assert [ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)]==[ast.dump(n) for n in ast.parse(updated).body if isinstance(n,ast.FunctionDef)]
with (p/'earth_source_inspection_v65_null_proof.json').open('x') as f:json.dump(dict(parent_sha256=hashlib.sha256(raw).hexdigest(),target_sha256=hashlib.sha256(updated).hexdigest(),only_opt_in_dispatch_module_changed=True,default_path_preserved=True),f,indent=2)
