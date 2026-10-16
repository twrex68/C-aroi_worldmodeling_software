"""Inspect exact export scope without opening numerical arrays."""
import json
from prepare_carrand_region143_context_v3 import E,read
d=read(E+'carrand_uncovered_source_plan_v1.work/CARRAND_UNCOVERED_SOURCE_PLAN_v1.json')
print(json.dumps({**{k:d[k] for k in ('target_cells','active_unowned_cells','active_groups','reader_halo','total_export_cells','maximum_query_cells')},
    'pairs':len(d['pairs']),'parts':[dict(part=p['part'],cells=p['cells'],pairs=len(p['tiles'])//2) for p in d['parts']]},indent=2))
