import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';q=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v12_carrand.py'
with (P/'carrand_glacial_width_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=dict(candidate=dict(path=q.relative_to(R).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest()))),f,indent=2);f.write('\n')
