import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
a=json.loads((P/'carrand_link_protection_v1.json').read_bytes().decode('utf-8'));inputs={k:a['inputs'][k] for k in ['partition','aux']}
for k,p in dict(survey=E/'carrand_link_protection_v1.work/CARRAND_LINK_PROTECTION_v1.json',terrain=P/'carrand_saral_terrain_v14.json').items():inputs[k]=dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest())
with (P/'carrand_link_contacts_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=inputs),f,indent=2);f.write('\n')
