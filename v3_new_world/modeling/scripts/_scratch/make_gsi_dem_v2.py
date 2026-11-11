"""Reject undeclared 16-bit RGB before Pillow silently reduces its precision.
REUSE CHECK: preserve v1's recorded real 8-bit probe results and byte identity;
v2 adds only an IHDR format gate. Tests prove exact accepted-format output.
"""
from pathlib import Path
import hashlib
root=Path(__file__).resolve().parents[4]
source=root/'ChatGPT/world_model/gsi_dem_v1.py';dest=source.with_name('gsi_dem_v2.py')
raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='5c41f58325b891b5f4dc68a925ab95b23a240daaf638a748811424fc818b9498'
old=b'    with Image.open(io.BytesIO(payload)) as image:'
new=b'''    if payload[8:16] != b'\\x00\\x00\\x00\\x0dIHDR' or payload[24:26] != b'\\x08\\x02':
        raise ValueError('Expected PNG IHDR declaring 8-bit RGB')
    with Image.open(io.BytesIO(payload)) as image:'''
assert raw.count(old)==1;raw=raw.replace(old,new)
compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
assert dest.read_bytes()==raw
print(hashlib.sha256(raw).hexdigest())
