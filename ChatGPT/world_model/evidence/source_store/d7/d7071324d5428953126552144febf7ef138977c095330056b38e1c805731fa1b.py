"""Schedule only the independently verified missing source rings."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_preparation_support_v1';PLAN=E+'carrand_growth_preparation_export_plan_v1.json'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','part'));ap.add_argument('--part',type=int);a=ap.parse_args();state=held(TAG)
support,sr=passed('carrand_growth_preparation_support_v1');verified,vr=passed('carrand_growth_preparation_support_verified_v1')
s=read(support['result']['control']['path']);v=read(verified['result']['control']['path']);assert s['counts']==v['counts']
if a.phase=='plan':
    tiles=[]
    for r in s['regions']:
        d=read(r['control']['path']);assert d['passed'];tiles.extend(d['tiles'])
    assert len(tiles)==296 and sum(t['cells'] for t in tiles)==4915560 and len({t['id'] for t in tiles})==296
    save(PLAN,dict(passed=True,metadata_only=True,inputs=dict(support=support['result']['control'],verification=verified['result']['control']),regions=s['regions'],tiles=tiles,parts=[dict(part=i//16+1,tiles=tiles[i:i+16]) for i in range(0,len(tiles),16)],export_cells=4915560,source_context_complete=False,post_saddle_context_applied=False,new_erosion_admitted=False,scope='Missing finite-context rings only. All source arrays retained; saddle application and whole operands remain pending. Each export part uses the unchanged original physical source reader.'))
    print(dict(plan=PLAN,parts=19,tiles=296));raise SystemExit(0)
plan=read(PLAN);assert a.part in [p['part'] for p in plan['parts']]
cfg=read(P+'carrand_growth_source_part_001_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(plan=ref(PLAN),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'))
cfg['execution']['prerequisites'] += [dict(stage='context_support',receipt=sr,control=support['result']['control']),dict(stage='context_support_verified',receipt=vr,control=verified['result']['control'])]
cfg['controller_pid']=state['controller_pid'];cfg['part']=a.part
stem='carrand_growth_preparation_export_%02d_v1'%a.part
sources={r['path']:r for r in deps['sources']};sources[T+'prepare_carrand_growth_preparation_exports_v1.py']=ref(T+'prepare_carrand_growth_preparation_exports_v1.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module='export_carrand_preparation_context_v5',worker_source=ref(T+'export_carrand_preparation_context_v5.py'),algorithm_signature='carrand-computational-preparation-ring-export-v1|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
