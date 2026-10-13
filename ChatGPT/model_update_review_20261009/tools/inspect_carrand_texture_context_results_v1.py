"""Compact read-only metadata summary without PowerShell JSON processing."""
import collections
import json
from prepare_carrand_region143_context_v3 import ROOT,E,read

out={}
for stem in ('carrand_texture_raw_context_plan_v1','carrand_texture_raw_contexts_v1','carrand_texture_raw_contexts_verified_v1',
             'carrand_texture_saddle_contexts_v1','carrand_texture_saddle_contexts_verified_v1'):
    if not (ROOT/E/(stem+'.json')).exists():continue
    r=read(E+stem+'.json');item=dict(passed=r['passed'],seconds=r['seconds'],active=r['accounting']['active_processes'])
    if r.get('result',{}).get('control'):
        d=read(r['result']['control']['path']);item['control']=r['result']['control']
        for k in ('owned_cells','context_cells','export_cells','reused_contexts','payload_bytes','regional_checks',
                  'all_preparation_context_gates_passed','saved_saddle_regions'):
            if k in d:item[k]=d[k]
        if 'regions' in d:item['regions']=len(d['regions'])
        if 'unresolved_preparation_contexts' in d:
            unresolved=d['unresolved_preparation_contexts'];item['unresolved_regions']=len(unresolved)
            by_gate=collections.defaultdict(list)
            for row in unresolved:
                for key in row['failed_checks']:by_gate[key].append(row['initial_region'])
            item['unresolved_by_gate']=dict(by_gate)
    out[stem]=item
print(json.dumps(out,indent=2))
