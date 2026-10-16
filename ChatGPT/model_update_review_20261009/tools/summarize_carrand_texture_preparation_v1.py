"""Summarize saved bounded native-preparation evidence without loading arrays."""
import json
from collections import Counter
from prepare_carrand_region143_context_v3 import ROOT,E,read
for stem in ('carrand_texture_preparation_part_1_v2','carrand_texture_preparation_part_2_v2','carrand_texture_preparation_verified_v2'):
    if not (ROOT/E/(stem+'.json')).exists():continue
    r=read(E+stem+'.json');out=dict(stem=stem,passed=r['passed'],seconds=r['seconds'],active=r['accounting']['active_processes'],peak_bytes=r['accounting']['reported_peak_job_memory_bytes'],output_bytes=r['final_output_bytes'])
    if r['passed']:
        c=read(r['result']['control']['path']);out.update(regions=len(c['regions']),checks=c['regional_checks'],array_bytes=c['output_array_bytes'])
        if c['full_driver_prepared']:
            out.update(owned_cells=sum(x['owned_cells'] for x in c['regions']),native_cells=sum(x['native_shape'][0]*x['native_shape'][1] for x in c['regions']),
                inherited_schedules=dict(Counter(x['inherited_tile_steps'] for x in c['regions'])),movable_floor_cells=sum(x['movable_floor_cells'] for x in c['regions']))
    else:out['failure']=r.get('reason')
    print(json.dumps(out))
