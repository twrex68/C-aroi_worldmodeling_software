"""Read-only compact summary of the verified native preparation inventory."""
import json
from prepare_carrand_region143_context_v3 import read,passed
r,_=passed('carrand_growth_preparation_support_verified_v1');d=read(r['result']['control']['path'])
print(json.dumps(dict(counts=d['counts'],passes=[dict(region=x['initial_region'],passes=x['pass_labels']) for x in d['regions'] if x['pass_labels']],largest=sorted(d['regions'],key=lambda x:x['missing_context_cells'],reverse=True)[:5])))
