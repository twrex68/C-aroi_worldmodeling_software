"""Recheck the cooperative deadline after a delayed pause wakeup.
REUSE CHECK: v7 adds opt-in pacing; the delayed-wakeup regression demonstrates
that a pre-sleep check alone can permit a request after the budget. Preserve v7
and all its live/retained source receipts. Zero pause keeps the same null path.
"""
from pathlib import Path
import hashlib
scripts=Path(__file__).resolve().parents[1]
source=scripts/'c1_etopo_windows_v7.py';dest=scripts/'c1_etopo_windows_v8.py'
raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='a96e424ad07689fbc57d5359c9e53841f5162bff083296e3b5d6b38660d62da2'
nl=b'\r\n' if b'\r\n' in raw else b'\n'
old=b'            if pause: time.sleep(pause)'
new='''            if pause:
                time.sleep(pause)
                if time.monotonic() + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached after pause')'''.encode().replace(b'\n',nl)
assert raw.count(old)==1;raw=raw.replace(old,new)
compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
assert dest.read_bytes()==raw
print(hashlib.sha256(raw).hexdigest())
