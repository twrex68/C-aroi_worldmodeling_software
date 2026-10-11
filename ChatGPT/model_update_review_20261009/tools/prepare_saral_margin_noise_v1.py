import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
paths=dict(context=E/'saral_margin_context_v1.work/SARAL_MARGIN_CONTEXT_v1.json',start=E/'carrand_gap_noise_v1.work/CARRAND_GAP_NOISE_v1.json',seed=E/'carrand_seeded_starts_v1.work/CARRAND_SEEDED_STARTS_v1.json')
p=dict(inputs={k:dict(path=v.relative_to(R).as_posix(),sha256=hashlib.sha256(v.read_bytes()).hexdigest()) for k,v in paths.items()})
with (P/'saral_margin_noise_v1.json').open('x',encoding='utf-8') as f:json.dump(p,f,indent=2);f.write('\n')
