"""Read compact current spatial survey results without numerical work."""
import json
from prepare_carrand_region143_context_v3 import read,passed
r,_=passed('carrand_growth_spatial_measurements_v1');d=read(r['result']['control']['path'])
print(json.dumps(dict(regions=len(d['regions']),geometry_bytes=d['geometry_bytes'],unresolved=d['unresolved_preparation_contexts'],all_local=d['all_local_spatial_gates_passed'])))
