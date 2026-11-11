"""Version the proven bounded-range downloader for the remaining approved departments."""
from pathlib import Path
import hashlib
p=Path(__file__).parent;s=(p/'district_france_range_20261110.py').read_text(encoding='utf-8')
s=s.replace("district_france_range_20261110/out","district_france_mainland_range_20261110/out").replace('time.monotonic()+1400','time.monotonic()+3400').replace("['D976','D974']","['D005','D009','D017','D028','D02A','D02B','D038','D040','D045','D066','D073','D074','D078','D091']")
assert 'district_france_mainland_range_20261110' in s
d=p/'district_france_mainland_range_20261110.py'
with d.open('x',encoding='utf-8') as f:f.write(s)
print(hashlib.sha256(d.read_bytes()).hexdigest())
