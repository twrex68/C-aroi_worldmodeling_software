"""Bind complete expanded raw source assembly and independent physical replay."""
import argparse
import ast
import datetime
import json
import re
import struct
import zipfile
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy
TAG='growth_raw_context_v1';PLAN=E+'carrand_growth_raw_context_plan_v1.json'
ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','hold','assemble','verify'));a=ap.parse_args()
if a.phase=='hold':
    s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Assemble and independently verify all52 expanded raw source contexts and physical equations; finish active erosion before serial bounded work. Preserve initial and post-saddle ownership separately.'))
    print(dict(hold=TAG,controller=s));raise SystemExit(0)
support,sr=passed('carrand_growth_preparation_support_v1');verified,vr=passed('carrand_growth_preparation_support_verified_v1');exports,er=passed('carrand_growth_preparation_exports_complete_v1');complete,cr=passed('carrand_growth_sources_complete_v1');post,pr=passed('carrand_growth_postsaddle_sources_v1')
source=read(complete['result']['control']['path']);s=read(support['result']['control']['path']);x=read(exports['result']['control']['path']);ps=read(post['result']['control']['path'])
if a.phase=='plan':
    by_id={r['initial_region']:r for r in source['regions']};post_by={r['initial_region']:r for r in ps['regions']};rows=[]
    for r in s['regions']:
        label=r['initial_region'];d=read(r['control']['path']);src=by_id[label];raw=read(src['control']['path']);b=r['context_bbox']
        assert raw['native_bbox']==r['source_bbox'] and raw['passed']
        rows.append(dict(initial_region=label,plan=r['control'],source=src['control'],post_saddle_candidate=post_by[label]['control'],context_bbox=b,source_bbox=r['source_bbox'],native_bbox=r['native_bbox'],owned_cells=raw['movable_source_cells'],post_saddle_candidate_cells=r['candidate_cells'],source_cells=raw['complete_source_cells'],context_cells=(b[1]-b[0])*(b[3]-b[2]),reusable_provider=None,export_tiles=d['tiles'],held_passes=r['passes'],source_context_assembled=False,saddle_context_applied=False))
    export_plan=read(E+'carrand_growth_preparation_export_plan_v1.json')
    assert sum(r['owned_cells'] for r in rows)==1374641 and sum(r['post_saddle_candidate_cells'] for r in rows)==1377734
    # Conservative live allocation estimate from actual field headers. Six full
    # source-sized workspaces plus coordinate/coverage arrays and 2GiB overhead.
    with zipfile.ZipFile(ROOT/source['regions'][0]['payload']['path']) as z:
        widths={}
        for name in z.namelist():
            if name=='native_bbox.npy':continue
            with z.open(name) as f:
                assert f.read(6)==b'\x93NUMPY';version=tuple(f.read(2));assert version in ((1,0),(2,0),(3,0))
                n=struct.unpack('<H' if version==(1,0) else '<I',f.read(2 if version==(1,0) else 4))[0];h=ast.literal_eval(f.read(n).decode('utf-8' if version==(3,0) else 'latin1'))
                widths[name[:-4]]=int(re.search(r'(\d+)$',h['descr']).group(1))
    estimates=[dict(initial_region=r['initial_region'],context_cells=r['context_cells'],estimated_peak_bytes=r['context_cells']*(6*sum(widths.values())+80)+2*1024**3) for r in rows]
    assert max(r['estimated_peak_bytes'] for r in estimates)<12_000_000_000
    save(PLAN,dict(passed=True,metadata_only=True,inputs=dict(support=support['result']['control'],support_verified=verified['result']['control'],complete_sources=complete['result']['control'],exports=exports['result']['control'],post_saddle_candidates=post['result']['control']),regions=rows,parts=export_plan['parts'],owned_cells=1374641,post_saddle_candidate_cells=1377734,context_cells=sum(r['context_cells'] for r in rows),field_widths=widths,resource_estimates=estimates,full_driver_prepared=False,scope='Raw pre-saddle source assembly only. Original initial source masks retained; separately verified post-saddle candidate controls remain authoritative for later saddle carry. No target expansion. Runtime12GB/1800s/256MiB limits remain enforced.'))
    print(json.dumps(dict(plan=PLAN,regions=len(rows),context_cells=sum(r['context_cells'] for r in rows),estimated_peak_bytes=max(r['estimated_peak_bytes'] for r in estimates))));raise SystemExit(0)
state=held(TAG);cfg=read(P+'carrand_growth_preparation_exports_complete_v1.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
cfg['inputs'].update(plan=ref(PLAN),context_schedule=ref(E+'carrand_growth_preparation_export_plan_v1.json'),boundary_hold=ref(CHAIN+'HOLD_'+TAG+'.json'),boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),adaptation=ref(E+'carrand_growth_raw_context_adaptation_v1.json'))
cfg['controller_pid']=state['controller_pid'];cfg['parts']=x['parts']
for key,r,rr in (('complete_raw_sources',complete,cr),('verified_ring_exports',exports,er),('post_saddle_candidates',post,pr)):
    cfg['inputs'][key]=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='raw_context_'+key,receipt=rr,control=r['result']['control']))
stem='carrand_growth_raw_contexts_v1';module='assemble_carrand_growth_raw_context_v1'
if a.phase=='verify':
    r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='assembled_raw_context',receipt=rr,control=r['result']['control']))
    stem='carrand_growth_raw_contexts_verified_v1';module='verify_carrand_growth_raw_context_v1'
sources={r['path']:r for r in deps['sources']}
old=read(P+'carrand_texture_raw_contexts_verified_v1.json')
for r in read(old['inputs']['provenance_dependencies']['path'])['sources']:
    if r['path'] in sources:assert sources[r['path']]['sha256']==r['sha256']
    sources[r['path']]=r
for name in ('stage_carrand_growth_raw_context_v1','prepare_carrand_growth_raw_context_v1','assemble_carrand_growth_raw_context_v1','verify_carrand_growth_raw_context_v1'):
    ast.parse((ROOT/T/(name+'.py')).read_text(encoding='utf-8'));sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-complete-growth-raw-context-v1|'+cfg['inputs']['plan']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(json.dumps(dict(report=E+stem+'.json',boundary=state['next_task'])))
