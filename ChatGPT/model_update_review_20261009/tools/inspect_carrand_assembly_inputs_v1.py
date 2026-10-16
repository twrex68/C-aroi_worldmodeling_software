"""Read small completion metadata while erosion continues; no array access."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
E = ROOT / 'ChatGPT/world_model/evidence'

for name in (
    'carrand_prepared_fit_membership_verified_v1.work/CARRAND_PREPARED_FIT_MEMBERSHIP_VERIFIED_v1.json',
    'carrand_texture_preparation_verified_v2.work/CARRAND_TEXTURE_PREPARATION_VERIFIED_v1.json',
    'carrand_texture_native_returns_verified_v1.work/CARRAND_NATIVE_RETURNS_VERIFIED_v4.json',
    'carrand_texture_native_returns_v1.work/CARRAND_COMPLETED_NATIVE_RETURNS_v2.json',
    'carrand_fit_region_121_segment_166_v1.work/CARRAND_FIT_REGION_GROWTH_SEGMENT_v3.json',
    'carrand_prepared_fit_membership_v2.work/CARRAND_PREPARED_FIT_MEMBERSHIP_v1.json',
):
    d = json.loads((E / name).read_text(encoding='utf-8-sig'))
    result = {'file': name, 'keys': list(d),
              'inputs': {k:v for k,v in d.get('inputs', {}).items()
                         if k in ('candidate', 'previous_returns_verified', 'preparation', 'regional_source')},
              'counts': {k:v for k,v in d.items() if isinstance(v, (int, float))}}
    for key in ('regions', 'combined_regions'):
        if key in d:
            result[key] = {'count': len(d[key]), 'first': d[key][0]}
    print(json.dumps(result))
