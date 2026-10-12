"""Prepare source/consumer seal migration from the completed footprint survey."""
import hashlib, json
from pathlib import Path
R = Path(__file__).resolve().parents[3]; P = R / 'ChatGPT/world_model/profiles'; E = R / 'ChatGPT/world_model/evidence'
p = json.loads((P / 'carrand_receiving_rasters_v1.json').read_bytes().decode('utf-8'))
for key, path in dict(survey=E / 'carrand_receiving_rasters_v1.work/CARRAND_RECEIVING_RASTERS_v1.json',
                       terrain=P / 'carrand_saral_terrain_v16.json').items():
    p['inputs'][key] = dict(path=path.relative_to(R).as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)
p['scope'] = 'Independently re-read original source bits/classes and current terrain for all 26 proposed seal cells, then bind their six unchanged controls.'
with (P / 'carrand_receiving_seals_v1.json').open('x', encoding='utf-8') as f:
    json.dump(p, f, indent=2); f.write('\n')
print('Prepared exact source/consumer seal contract')
