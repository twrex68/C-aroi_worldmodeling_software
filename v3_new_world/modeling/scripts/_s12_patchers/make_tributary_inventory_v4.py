"""Parameterize the existing complete-tributary inventory for approved 75 m data."""
from pathlib import Path
import ast, hashlib

root=Path(__file__).resolve().parents[1]
parent=root/'_scratch/tributary_inventory_20261031_v3.py'
raw=parent.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='abd7af852b1f352d6acd4726ca38bd45cc30c35a3fac1601bb3f3849a2f85173'
s=raw.decode('utf-8')
needle="    ap.add_argument('--required-district',required=True,type=int)"
assert s.count(needle)==1
s=s.replace(needle,needle+"\n    ap.add_argument('--fine-step-km',required=True,type=float)")
needle="    os.environ['NUMBA_CACHE_DIR']=a.cache"
s=s.replace(needle,"    if not .075<=a.fine_step_km<=.25:raise ValueError('approved 75-250 m resolution interval required')\n"+needle)
assert s.count('/.25')==4
s=s.replace('/.25','/a.fine_step_km')
s=s.replace("'fine_local_bounds_km':bounds,","'fine_step_km':a.fine_step_km,'fine_local_bounds_km':bounds,")
s=s.replace('not a finished 250 m downstream product','not a finished fine-grid downstream product')
ast.parse(s)
p=root/'_scratch/tributary_inventory_20261031_v4.py'
assert not p.exists()
p.write_bytes(s.encode('utf-8'))
print(hashlib.sha256(p.read_bytes()).hexdigest())
