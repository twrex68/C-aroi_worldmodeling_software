"""Inspect source bindings and existing proof metadata; no numerical imports."""
import json
from pathlib import Path
from carrand_original_postgrowth_v1 import packet

ROOT = Path(__file__).resolve().parents[3]
source = ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
_, info = packet(source.read_text(encoding='utf-8'))
print(json.dumps(info))
for name in ('carrand_fit_followers_v2', 'carrand_expanded_spread_v1',
             'carrand_postfit_context_v5', 'carrand_texture_dependencies_closed_v1',
             'carrand_texture_extended_contexts_v2', 'carrand_texture_preparation_verified_v2'):
    receipt = ROOT/'ChatGPT/world_model/evidence'/f'{name}.json'
    data = json.loads(receipt.read_text(encoding='utf-8'))
    control = data.get('control') or data.get('worker', {}).get('control')
    if not control:
        worker_path = receipt.with_suffix('.work')/'worker.json'
        if worker_path.exists():
            control = json.loads(worker_path.read_text(encoding='utf-8')).get('control')
    print(json.dumps(dict(receipt=name, keys=sorted(data), control=control)))
