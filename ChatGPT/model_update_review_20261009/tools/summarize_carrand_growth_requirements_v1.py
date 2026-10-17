"""Summarize actual measured preparation gaps and inspect original branch code."""
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read,ref,passed
from carrand_durable_metadata_v1 import save
s,_=passed('carrand_growth_spatial_measurements_v1');r,_=passed('carrand_growth_driver_requirements_v2');d=read(r['result']['control']['path']);sp=read(s['result']['control']['path'])
summary=dict(passed=True,spatial=s['result']['control'],requirements=r['result']['control'],regions=len(d['regions']),geometry_bytes=sp['geometry_bytes'],unresolved_local=sp['unresolved_preparation_contexts'],extensions=[dict(initial_region=x['initial_region'],old_bbox=x['native_bbox'],new_bbox=x['proposed_context_bbox'],added_cells=(x['proposed_context_bbox'][1]-x['proposed_context_bbox'][0])*(x['proposed_context_bbox'][3]-x['proposed_context_bbox'][2])-(x['native_bbox'][1]-x['native_bbox'][0])*(x['native_bbox'][3]-x['native_bbox'][2]),hills=x['hill_components'],groups=x['island_group_closure']) for x in d['regions'] if x['context_extension_required']],missing_noise_count=len(d['missing_noise_providers']),missing_noise=d['missing_noise_providers'],unresolved_water=d['unresolved_water_regions'],global_class_density_equivalence_independently_proven=False,noise_operands_complete=False,full_driver_prepared=False,new_erosion_admitted=False)
save(E+'carrand_growth_spatial_summary_v1.json',summary)
print(json.dumps({k:v for k,v in summary.items() if k not in ('missing_noise','extensions')}));print(json.dumps(dict(extensions=[{k:v for k,v in x.items() if k not in ('hills','groups')} for x in summary['extensions']])))
driver=ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'
lines=driver.read_text(encoding='utf-8').splitlines();print('\n'.join('%d: %s'%(i+1,lines[i]) for i in range(2090,2120)))
