"""Allow explicit bounded request time while preserving v10's 30-second default.
REUSE: v10 verified transport, failure retention, HTTPS and byte limits.
The independent owner still enforces total execution and output limits.
"""
from pathlib import Path
import hashlib
scripts=Path(__file__).resolve().parents[1]
raw=(scripts/'c1_etopo_windows_v10.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='bc85a95a8d2806a95e6fdd2e286237333d83629512f9216f67c0b9a1ac0942bf'
nl=b'\r\n' if b'\r\n' in raw else b'\n'
replacements=[
 (b'def verified_windows_response(url, per, evidence):',b'def verified_windows_response(url, per, evidence, *, request_seconds=30):'),
 (b"    exe = shutil.which('curl.exe')",nl.join([b'    if type(request_seconds) is not int or not 1 <= request_seconds <= 120:',b"        raise ValueError('request_seconds must be an integer from 1 to 120')",b"    exe = shutil.which('curl.exe')"])),
 (b"'--max-time', '30', '--max-filesize'",b"'--max-time', str(request_seconds), '--max-filesize'"),
 (b'subprocess.run(command, capture_output=True, timeout=35)',b'subprocess.run(command, capture_output=True, timeout=request_seconds + 5)')]
for old,new in replacements:
 assert raw.count(old)==1,old
 raw=raw.replace(old,new)
dest=scripts/'c1_etopo_windows_v11.py';compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
print(hashlib.sha256(raw).hexdigest())
