"""Export only the measured whole-feature context extensions."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_spatial_v1';state=held(TAG);r,rr=passed('carrand_growth_driver_requirements_v2');d=read(r['result']['control']['path']);tiles=[];rows=[]
for row in d['regions']:
    if not row['context_extension_required']:continue
    b=row['native_bbox'];c=row['proposed_context_bbox'];assert c[0]<=b[0]<b[1]<=c[1] and c[2]<=b[2]<b[3]<=c[3]
    rects=[[c[0],b[0],c[2],c[3]],[b[1],c[1],c[2],c[3]],[b[0],b[1],c[2],b[2]],[b[0],b[1],b[3],c[3]]];local=[]
    for rect in rects:
        for y in range(rect[0],rect[1],128):
            for x in range(rect[2],rect[3],384):
                bb=[y,min(rect[1],y+128),x,min(rect[3],x+384)];local.append(dict(id='growth_extension_%03d_%03d'%(row['initial_region'],len(local)),initial_region=row['initial_region'],bbox=bb,cells=(bb[1]-bb[0])*(bb[3]-bb[2])))
    assert sum(t['cells'] for t in local)==(c[1]-c[0])*(c[3]-c[2])-(b[1]-b[0])*(b[3]-b[2])
    tiles.extend(local);rows.append(dict(initial_region=row['initial_region'],old_bbox=b,new_bbox=c,tiles=local))
assert len(rows)==6 and len(tiles)==24 and sum(t['cells'] for t in tiles)==42170
plan=E+'carrand_growth_extensions_plan_v1.json';save(plan,dict(passed=True,metadata_only=True,inputs=dict(requirements=r['result']['control']),regions=rows,tiles=tiles,parts=[dict(part=1,tiles=tiles)],cells=42170,whole_context_assembled=False,independent_context_verified=False,full_driver_prepared=False))
cfg=read(P+'carrand_growth_preparation_export_01_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(plan=ref(plan),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'));cfg['controller_pid']=state['controller_pid'];cfg['part']=1
cfg['execution']['prerequisites'].append(dict(stage='measured_whole_feature_requirements',receipt=rr,control=r['result']['control']))
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_growth_extensions_v1.py']=ref(T+'prepare_carrand_growth_extensions_v1.py')
stem='carrand_growth_extensions_export_v1';deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='export_carrand_preparation_context_v5',worker_source=ref(T+'export_carrand_preparation_context_v5.py'))
validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',regions=6,tiles=24,cells=42170))
