"""Compact authoritative geometry and working-grid progress."""
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read
for stem in ('carrand_texture_geometry_v1',*('carrand_texture_fine_'+stage+'_v1' for stage in ('start','k','d','u','acc','rounding','verify'))):
    if not (ROOT/E/(stem+'.json')).exists():continue
    r=read(E+stem+'.json');out=dict(stem=stem,passed=r['passed'],seconds=r['seconds'],active=r['accounting']['active_processes'],peak_bytes=r['accounting']['reported_peak_job_memory_bytes'],output_bytes=r['final_output_bytes'])
    if r['passed']:
        c=read(r['result']['control']['path']);out.update(regions=len(c['regions']),checks=c['regional_checks'],model_cells=c['model_cells'])
        if 'branches' in c:out['branches']=c['branches']
        largest=max(c['regions'],key=lambda x:x['model_cells']);out['largest_region']={k:largest[k] for k in ('initial_region','model_shape','model_cells')}
    print(json.dumps(out))
