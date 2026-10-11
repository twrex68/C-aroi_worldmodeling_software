import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
paths=dict(review=E/'carrand_estuary_review_v3.work/CARRAND_ESTUARY_REVIEW_v3.json',superseded=E/'carrand_estuary_review_v2.work/CARRAND_ESTUARY_REVIEW_v2.json')
with (P/'carrand_estuary_verify_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs={k:dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for k,p in paths.items()}),f,indent=2);f.write('\n')
