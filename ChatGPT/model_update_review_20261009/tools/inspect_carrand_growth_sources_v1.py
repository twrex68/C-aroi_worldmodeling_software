"""Read saved metadata only; do not load or recompute terrain arrays."""
import json
from prepare_carrand_region143_context_v3 import E,read,passed
r,_=passed('carrand_growth_source_plans_v2');d=read(r['result']['control']['path'])
p,_=passed('carrand_growth_source_plans_verified_v2');v=read(p['result']['control']['path'])
print(json.dumps(dict(passed=v['passed'],regions=len(d['regions']),source_cells=d['source_cells'],context_cells=d['owned_cells'],buffer_cells=d['buffer_cells_including_overlaps'],parts=[p['part'] for p in d['parts']],tiles=len(d['tiles']),checks=len(v['checks']),largest=sorted(d['regions'],key=lambda r:r['buffer_cells'],reverse=True)[:3])))
