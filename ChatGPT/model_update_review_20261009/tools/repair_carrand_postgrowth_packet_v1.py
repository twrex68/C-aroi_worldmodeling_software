"""Preserve a source-inspection failure and correct its import assumption."""
import hashlib
from pathlib import Path
from carrand_durable_metadata_v1 import save

ROOT = Path(__file__).resolve().parents[3]
rel = 'ChatGPT/model_update_review_20261009/tools/carrand_original_postgrowth_v1.py'
p = ROOT/rel
raw = p.read_bytes()
old = '    assert not any(isinstance(n, (ast.Import, ast.ImportFrom)) for root in nodes for n in ast.walk(root))\n'
new = ('    imports = [n for root in nodes for n in ast.walk(root)\n'
       '               if isinstance(n, (ast.Import, ast.ImportFrom))]\n'
       "    assert [(n.lineno, ast.unparse(n)) for n in imports] == [(3477, 'from scipy.interpolate import PchipInterpolator')]\n")
source = raw.decode('utf-8')
assert source.count(old) == 1
save('ChatGPT/world_model/evidence/carrand_postgrowth_packet_failure_v1.json', dict(
    passed=False, source_path=rel, source_sha256=hashlib.sha256(raw).hexdigest(), source_text=source,
    command='inspect_carrand_postgrowth_packet_v1.py', exit_code=1,
    exception='AssertionError at original_nodes: assumption that the suffix contains no imports',
    finding='The original optional type-4 canyon branch imports PchipInterpolator at line3477. Source parsing and compilation do not execute that import.',
    resolution='Preserve that original statement and require its exact import identity; no numerical branch or input changed.',
    terrain_arrays_read_or_written=False, numerical_execution_performed=False))
p.write_bytes(source.replace(old, new).encode('utf-8'))
print('Original failed adapter retained in evidence; exact optional import allowed in the source packet.')
