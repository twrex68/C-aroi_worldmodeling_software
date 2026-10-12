"""Bind the new source/consumer candidates and the independently checked mask."""
import hashlib, json
from pathlib import Path
R=Path(__file__).resolve().parents[3]; P=R/'ChatGPT/world_model/profiles'; E=R/'ChatGPT/world_model/evidence'; C=R/'ChatGPT/model_update_review_20261009/terrain_candidates_v2'
old=json.loads((P/'carrand_receiving_rasters_v1.json').read_bytes().decode('utf-8'))
inputs={k:v for k,v in old['inputs'].items() if k.startswith('cearoi_') or k=='registration'}
for key,path in dict(candidate_source=C/'l3_uplift_field_v27_carrand.py',candidate_glacial=C/'l3_glacial_v13_carrand.py',legacy_glacial=C/'l3_glacial_v12_carrand.py',seal=E/'carrand_receiving_seals_v1.work/CARRAND_RECEIVING_SEALS_v1.json',survey=E/'carrand_receiving_rasters_v1.work/CARRAND_RECEIVING_RASTERS_v1.json').items():
    inputs[key]=dict(path=path.relative_to(R).as_posix(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),bytes=path.stat().st_size)
with (P/'carrand_receiving_seal_verify_v1.json').open('x',encoding='utf-8') as f:
    json.dump(dict(inputs=inputs),f,indent=2);f.write('\n')
print('Prepared actual receiving-only source/consumer operator verification')
