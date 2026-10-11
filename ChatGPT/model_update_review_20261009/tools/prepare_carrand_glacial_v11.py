import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles'
paths=dict(legacy=R/'v3_new_world/modeling/scripts/l3_glacial_v10.py',candidate=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v11_carrand.py')
with (P/'carrand_glacial_v11.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs={k:dict(path=v.relative_to(R).as_posix(),sha256=hashlib.sha256(v.read_bytes()).hexdigest()) for k,v in paths.items()}),f,indent=2);f.write('\n')
