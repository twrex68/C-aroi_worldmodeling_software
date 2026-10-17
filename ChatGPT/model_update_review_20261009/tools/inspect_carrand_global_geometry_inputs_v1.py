"""Read-only source binding and original preparation dependencies."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,read
cfg=read(P+'carrand_growth_spatial_measurements_v3.json')
print('SPATIAL INPUTS',cfg['inputs'])
b=read(cfg['inputs']['source_binding']['path']);print('SOURCE BINDING',b)
src=(ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py').read_text(encoding='utf-8').splitlines()
for lo,hi in ((756,825),(2148,2176),(2460,2518)):
    print('DRIVER',lo,hi);print('\n'.join(f'{i+1}: {src[i]}' for i in range(lo-1,hi)))
