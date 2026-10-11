import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[3];P=R/'ChatGPT/world_model/profiles';E=R/'ChatGPT/world_model/evidence'
p=json.loads((P/'saral_margin_context_v1.json').read_bytes().decode('utf-8'));inputs={k:p['inputs'][k] for k in ['partition','reference']}
f=json.loads((P/'carrand_falls_bed_review_v1.json').read_bytes().decode('utf-8'));inputs['whole_mask']=f['inputs']['whole_mask']
paths=dict(falls_terrain=E/'carrand_falls_terrain_integration_v1.work/CARRAND_FALLS_TERRAIN_v1.json',falls_beds=E/'carrand_falls_beds_v1.work/CARRAND_FALLS_BED_DESIGN_v1.json',outlet=E/'carrand_outlet_corrected_v3.work/CARRAND_OUTLET_CORRECTED_v1.json',patch=E/'carrand_outlet_corrected_v3.work/CARRAND_OUTLET_TOPOLOGY_PATCH_v1.npz',falls_approval=P/'carrand_falls_beds_approval_v1.json',island_approval=P/'carrand_break_islands_approval_v1.json')
for k,q in paths.items():inputs[k]=dict(path=q.relative_to(R).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest())
settings=dict(bounds_en_km=[-30,190,-70,320],grid_step_km=1.,guide_knots_en_km=[[50,0],[62,30],[56,80],[87,150],[76,195],[110,250],[105,300]],axis_depth_knots_m=[35,45,62,88,108,136,150],channel_sigma_knots_km=[6,8,10,12,16,18,22],nearshore_taper_km=3.)
with (P/'carrand_estuary_review_v2.json').open('x',encoding='utf-8') as f:json.dump(dict(inputs=inputs,proposal=settings,status='proposal_for_author_review_not_terrain_adoption'),f,indent=2);f.write('\n')
