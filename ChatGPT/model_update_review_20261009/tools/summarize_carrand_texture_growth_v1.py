"""Report completed raw-growth and native-return evidence without array reads."""
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read
complete=read(E+'carrand_texture_growth_chain_v1/COMPLETE.json')
print(json.dumps(dict(regions=complete['region_count'],model_cells=complete['model_cells'],steps_per_region=complete['steps_per_region'],
    checkpoints=complete['exact_published_checkpoints'],receipt_seconds=sum(r['seconds'] for r in complete['regions']),
    maximum_peak_memory_bytes=max(r['peak_memory_bytes'] for r in complete['regions']),
    maximum_job_seconds=max(r['seconds'] for r in complete['regions']))))
for stem in ('carrand_texture_growth_equivalence_v1','carrand_texture_native_returns_v1','carrand_texture_native_returns_verified_v1'):
    r=read(E+stem+'.json');c=read(r['result']['control']['path'])
    out=dict(stem=stem,passed=r['passed'],seconds=r['seconds'],active=r['accounting']['active_processes'])
    out.update({k:c[k] for k in ('native_owned_cells','native_fit_cells','combined_native_owned_cells','constraint_counts','independent_regional_checks','maximum_float64_difference_m') if k in c})
    if 'combined_regions' in c:out['combined_region_count']=len(c['combined_regions'])
    print(json.dumps(out))
