"""Read original region-kind setup and driver table loading, without arrays."""
from prepare_carrand_region143_context_v3 import ROOT
p=ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
s=p.read_text(encoding='utf-8').splitlines()
for lo,hi in ((756,777),(1930,1960)):
    print('\n'.join(f'{i+1}: {s[i]}' for i in range(lo-1,hi)))
for i,line in enumerate(s,1):
    if 'table =' in line or 'table=' in line:print(i,line)
