"""Repair the candidate v9 transport's missing local os import.
The first focused test exposed NameError before any live native acquisition.
Keep the failed candidate and its default-path proof as evidence.
"""
from pathlib import Path
import hashlib
scripts=Path(__file__).resolve().parents[1]
raw=(scripts/'c1_etopo_windows_v9.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='cedd4678d60eaffa4cb0c693d10c2b2fea767206e447fc3cfa4cec721ef2ede1'
old=b'    import contextlib\r\n    import io\r\n' if b'\r\n' in raw else b'    import contextlib\n    import io\n'
assert raw.count(old)==1
raw=raw.replace(old,b'    import os\r\n' if b'\r\n' in raw else b'    import os\n')
dest=scripts/'c1_etopo_windows_v10.py';compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
print(hashlib.sha256(raw).hexdigest())
