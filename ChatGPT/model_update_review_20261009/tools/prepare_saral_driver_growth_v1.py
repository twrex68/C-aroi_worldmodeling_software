import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles'
p=json.loads((P/'saral_driver_controls_v1.json').read_bytes().decode('utf-8'))
q=R/'ChatGPT/world_model/evidence/saral_driver_controls_v1.json';p['inputs']['measured_pilot']=dict(path=q.relative_to(R).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest(),bytes=q.stat().st_size)
p['scope']='Actual up-to-600-step driver core growth after measured pilot; all component fits and later terrain stages remain.'
with (P/'saral_driver_growth_v1.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
