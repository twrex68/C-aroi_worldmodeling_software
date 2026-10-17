"""Export the actual neighboring upland context selected from verified sources."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='region110_context_v1';state=held(TAG);r,rr=passed('carrand_region110_upland_context_v1');d=read(r['result']['control']['path']);b=d['current_bbox'];c=d['witness']['proposed_bbox'];tiles=[]
rects=[[c[0],b[0],c[2],c[3]],[b[1],c[1],c[2],c[3]],[b[0],b[1],c[2],b[2]],[b[0],b[1],b[3],c[3]]]
for rect in rects:
    for y in range(rect[0],rect[1],128):
        for x in range(rect[2],rect[3],384):
            bb=[y,min(rect[1],y+128),x,min(rect[3],x+384)];tiles.append(dict(id='region110_upland_extension_%03d'%len(tiles),initial_region=110,bbox=bb,cells=(bb[1]-bb[0])*(bb[3]-bb[2])))
assert len(tiles)==3 and sum(t['cells'] for t in tiles)==d['witness']['added_cells']==17024 and not d['held_pass_contacts']
plan=E+'carrand_region110_context_export_plan_v1.json';save(plan,dict(passed=True,metadata_only=True,inputs=dict(witness=r['result']['control']),regions=[dict(initial_region=110,old_bbox=b,new_bbox=c,tiles=tiles)],tiles=tiles,parts=[dict(part=1,tiles=tiles)],cells=17024,source_context_assembled=False,branch_equivalence_proven=False,full_driver_prepared=False))
cfg=read(P+'carrand_growth_extensions_export_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(plan=ref(plan),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid'];cfg['part']=1
cfg['execution']['prerequisites'].append(dict(stage='actual_upland_context_witness',receipt=rr,control=r['result']['control']))
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_region110_context_export_v1.py']=ref(T+'prepare_carrand_region110_context_export_v1.py')
stem='carrand_region110_context_export_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
