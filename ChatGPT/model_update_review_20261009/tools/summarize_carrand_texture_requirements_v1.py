"""Read-only compact summary of dependency measurements."""
import json
from prepare_carrand_region143_context_v3 import E,read
d=read(E+'carrand_texture_driver_requirements_v2.work/CARRAND_TEXTURE_DRIVER_REQUIREMENTS_v2.json')
print(json.dumps(dict(extensions=d['context_extensions'],missing_noises=d['missing_noise_providers'],
    water=[dict(region=r['initial_region'],box=r['native_bbox'],core=r['core_bbox'],missing=r['missing_water_cells']) for r in d['regions'] if r['missing_water_cells']],
    extensions_detail=[dict(region=r['initial_region'],box=r['native_bbox'],proposed=r['proposed_context_bbox'],hills=r['hill_components'],groups=r['island_group_closure']) for r in d['regions'] if r['context_extension_required']],
    global_groups=[dict(region=r['initial_region'],groups=r['island_group_closure']) for r in d['regions'] if r['island_group_closure']],
    noise_provider_count=len({p['control']['path'] for r in d['regions'] for p in r['noise_providers'].values() if p})),indent=2))
