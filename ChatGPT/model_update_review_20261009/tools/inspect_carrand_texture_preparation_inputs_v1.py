"""Read only metadata needed for the additional-context preparation adapter."""
import json
from prepare_carrand_region143_context_v3 import P,E,read
cfg=read(P+'carrand_texture_dependencies_closed_v1.json')
print('INPUTS',json.dumps(cfg['inputs']))
closed=read(E+'carrand_texture_dependencies_closed_v1.work/CARRAND_TEXTURE_DEPENDENCIES_CLOSED_v1.json')
for label in (67,89,180,181,182,184,185):
    row=next(r for r in closed['regions'] if r['initial_region']==label)
    print('ROW',json.dumps(row))
print('TOTAL_CORE_CELLS',sum((r['core_bbox'][1]-r['core_bbox'][0])*(r['core_bbox'][3]-r['core_bbox'][2]) for r in closed['regions']))
