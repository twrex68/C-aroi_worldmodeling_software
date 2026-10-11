import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';T=R/'ChatGPT/model_update_review_20261009'
prior=json.loads((P/'carrand_fresh_evolution_v1.json').read_bytes().decode('utf-8'))
inputs={k:v for k,v in prior['inputs'].items() if k.startswith('cearoi_') or k=='registration'}
paths=dict(source=R/'ChatGPT/world_model/evidence/saral_source_design_v2.work/SARAL_DESIGNED_SOURCE_CORE_v2.json',legacy_driver=T/'terrain_candidates_v2/l3_mountain_lem_v44_carrand.py',candidate_driver=T/'terrain_candidates_v2/l3_mountain_lem_v45_saral.py',controls=T/'tools/saral_driver_controls_v1.py')
for k,p in paths.items():inputs[k]=dict(path=p.relative_to(R).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
with (P/'saral_driver_controls_v1.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=inputs,scope='Actual bounded driver hold and resampling pilot, not final terrain.'),f,indent=2);f.write('\n')
