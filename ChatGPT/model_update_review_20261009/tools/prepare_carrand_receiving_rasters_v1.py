"""Bind the full registered receiving-link footprint survey."""
import ast
import hashlib
import json
from pathlib import Path
R = Path(__file__).resolve().parents[3]
P = R / 'ChatGPT/world_model/profiles'
T = R / 'ChatGPT/model_update_review_20261009'
p = json.loads((P / 'carrand_link_protection_v1.json').read_bytes().decode('utf-8'))
old = json.loads((P / 'saral_driver_controls_v1.json').read_bytes().decode('utf-8'))
for name in ('cearoi_s12_sheet_geom_v2', 'cearoi_s12_sheet_geom_v1', 'cearoi_native_geom_v1', 'cearoi_metric_v1', 'registration'):
    p['inputs'][name] = old['inputs'][name]
for name, path in dict(candidate=T / 'terrain_candidates_v2/l3_glacial_v12_carrand.py',
                       measured_survey=R / 'ChatGPT/world_model/evidence/carrand_link_protection_v1.json').items():
    p['inputs'][name] = dict(path=path.relative_to(R).as_posix(), sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)
for name in ('survey_carrand_receiving_rasters_v1.py', 'carrand_receiving_raster_v1.py'):
    ast.parse((T / 'tools' / name).read_text(encoding='utf-8'))
p['scope'] = 'All 148 local repaired links with actual registered profiler support; at most 1.5 million cropped cells, retained evidence under existing serial limits.'
with (P / 'carrand_receiving_rasters_v1.json').open('x', encoding='utf-8') as f:
    json.dump(p, f, indent=2); f.write('\n')
print('Prepared all 148 receiving-link raster footprints')
