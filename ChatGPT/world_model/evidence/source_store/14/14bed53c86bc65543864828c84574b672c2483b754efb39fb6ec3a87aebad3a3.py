"""Bind verified expanded raw arrays to original ordered saddle providers."""
import argparse
import ast
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_raw_context_v1';BRIDGE=E+'carrand_growth_expanded_source_bridge_v1.json'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('bridge','apply','verify'));a=ap.parse_args();state=held(TAG)
raw,rr=passed('carrand_growth_raw_contexts_v1');proof,pr=passed('carrand_growth_raw_contexts_verified_v1')
d=read(raw['result']['control']['path']);v=read(proof['result']['control']['path']);assert v['inputs']['candidate']==raw['result']['control'] and v['raw_context_verified']
if a.phase=='bridge':
    rows=[]
    for r,p in zip(d['regions'],v['regions']):
        label=r['initial_region'];assert p['initial_region']==label and p['payload']==r['payload'] and read(p['control']['path'])['passed']
        b=r['context_bbox'];path=E+'carrand_growth_expanded_raw_region_%03d_v1.json'%label
        save(path,dict(passed=True,initial_region=label,native_bbox=b,native_shape=[b[1]-b[0],b[3]-b[2]],payload=r['payload'],original_source=r['source'],expanded_verification=p['control'],raw_context=raw['result']['control'],initial_source_cells=r['owned_cells'],post_saddle_candidate=r['post_saddle_candidate'],source_phase='raw_before_saddle',full_driver_prepared=False))
        rows.append(dict(initial_region=label,control=ref(path),payload=r['payload']))
    assert len(rows)==52
    save(BRIDGE,dict(passed=True,metadata_only=True,inputs=dict(raw=raw['result']['control'],verification=proof['result']['control']),regions=rows,scope='Register already independently verified expanded source payloads; no array rewrite. Initial source masks and separate prior post-saddle candidates remain retained.'))
    print(BRIDGE);raise SystemExit(0)
cfg=read(P+'carrand_growth_postsaddle_sources_verified_v2.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(complete_sources=ref(BRIDGE),raw_verified=proof['result']['control'],boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),expanded_adaptation=ref(E+'carrand_growth_expanded_saddle_adaptation_v1.json'))
cfg['controller_pid']=state['controller_pid'];cfg['execution']['prerequisites'].append(dict(stage='expanded_raw_verified',receipt=pr,control=proof['result']['control']))
stem='carrand_growth_expanded_saddles_v1';module='build_carrand_growth_saddle_sources_v1'
if a.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='expanded_saddles_applied',receipt=rr,control=r['result']['control']))
    stem='carrand_growth_expanded_saddles_verified_v1';module='verify_carrand_growth_expanded_saddles_v1'
sources={r['path']:r for r in deps['sources']}
for name in ('stage_carrand_growth_expanded_saddles_v1','prepare_carrand_growth_expanded_saddles_v1','verify_carrand_growth_expanded_saddles_v1'):
    ast.parse((ROOT/T/(name+'.py')).read_text(encoding='utf-8'));sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-original-expanded-saddle-context-v1|'+cfg['inputs']['complete_sources']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(E+stem+'.json')
