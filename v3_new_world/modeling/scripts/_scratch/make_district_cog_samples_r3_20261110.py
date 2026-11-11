"""Preserve partial acquired cells when the bounded source deadline is reached."""
from pathlib import Path
import hashlib
p=Path(__file__).with_name('district_cog_samples_20261110_r2.py');raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8b2ac1bf4cd7c4f793b75ee2b605b5e9946931549b887379312557be30c4eec3'
s=raw.decode('utf-8');s=s.replace("        # Each retained source file keeps its own metadata and contribution mask.","        result['complete_request_set']=True\n        # Each retained source file keeps its own metadata and contribution mask.")
old="                if time.monotonic()+45>deadline:raise TimeoutError('Source window allocation exhausted')"
assert s.count(old)==1
s=s.replace(old,"                if time.monotonic()+45>deadline:\n                    result['complete_request_set']=False\n                    result['unattempted_source_files']=assets[si-1:]\n                    break")
dest=p.with_name('district_cog_samples_20261110_r3.py');assert not dest.exists();dest.write_bytes(s.encode('utf-8'));print(hashlib.sha256(dest.read_bytes()).hexdigest())
