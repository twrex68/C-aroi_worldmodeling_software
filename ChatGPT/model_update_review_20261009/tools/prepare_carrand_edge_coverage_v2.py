"""Bind the exhaustive centre checks to the native-coast edge repair."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOLS = Path(__file__).parent
PROFILES = ROOT / 'ChatGPT/world_model/profiles'
source = (TOOLS / 'verify_carrand_estuary_coverage_v1.py').read_text(encoding='utf-8')
source = source.replace('carrand_saral_terrain_reader_v12', 'carrand_saral_terrain_reader_v13')
source = source.replace('carrand_estuary_coverage_v1.json', 'carrand_estuary_coverage_v2.json')
source = source.replace("not after['estuary_applied'].any()", "not after['estuary_applied'].any() and not after['falls_edge_extended'].any()")
source = source.replace('five remaining high-water gaps', 'five original high-water sampling gaps (fixed by the separately verified edge reader)')
ast.parse(source)
with (TOOLS / 'verify_carrand_estuary_coverage_v2.py').open('x', encoding='utf-8') as f:
    f.write(source)
profile = json.loads((PROFILES / 'carrand_estuary_coverage_v1.json').read_text(encoding='utf-8'))
for key, rel in {'manifest': 'ChatGPT/world_model/profiles/carrand_saral_terrain_v16.json',
                 'edge_check': 'ChatGPT/world_model/evidence/carrand_falls_edge_verified_v1.json'}.items():
    path = ROOT / rel
    profile['inputs'][key] = dict(path=rel, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), bytes=path.stat().st_size)
profile['scope'] = 'Recheck all accepted lake and fine-island centres after the native-coast edge correction; retain the original source-gap diagnostics.'
with (PROFILES / 'carrand_estuary_coverage_v2.json').open('x', encoding='utf-8') as f:
    json.dump(profile, f, indent=2)
    f.write('\n')
print('Prepared exhaustive coverage on terrain manifest v16')
