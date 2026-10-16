"""Bound complete numeric verification in separately budgeted source batches."""
import argparse
import ast
import json
import re
import struct
import zipfile
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('schedule','verify'));ap.add_argument('--batch',type=int);a=ap.parse_args()
state=held('growth_source_v1');r,rr=passed('carrand_growth_source_plans_v2');plan=read(r['result']['control']['path'])
exports=[];tiles=[]
for p in plan['parts']:
    q,qr=passed('carrand_growth_source_part_%03d_v2'%p['part']);d=read(q['result']['control']['path'])
    assert d['inputs']['plan']==r['result']['control'] and [t['id'] for t in d['tiles']]==[t['id'] for t in p['tiles']]
    exports.append(dict(receipt=qr,control=q['result']['control']));tiles.extend(d['tiles'])
schedule_path=E+'carrand_growth_source_verification_schedule_v1.json'
if a.phase=='schedule':
    # Parse original constants and NPY headers only: no numerical arrays imported.
    tree=ast.parse((ROOT/T/'inspect_carrand_driver_preparation_v3.py').read_text(encoding='utf-8-sig'))
    keys=ast.literal_eval(next(n.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='KEYS' for t in n.targets)))
    tree=ast.parse((ROOT/T/'verify_carrand_fit_region_source_v5.py').read_text(encoding='utf-8-sig'))
    extra=ast.literal_eval(next(n.value for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='extra' for t in n.targets)))
    with zipfile.ZipFile(ROOT/tiles[0]['payload']['path']) as z:
        widths={}
        for k in keys+extra:
            with z.open(k+'.npy') as f:
                assert f.read(6)==b'\x93NUMPY';version=tuple(f.read(2));assert version in ((1,0),(2,0),(3,0))
                n=struct.unpack('<H' if version==(1,0) else '<I',f.read(2 if version==(1,0) else 4))[0]
                header=ast.literal_eval(f.read(n).decode('utf-8' if version==(3,0) else 'latin1'))
                widths[k]=int(re.search(r'(\d+)$',header['descr']).group(1))
    prior_cells=read(read(P+'carrand_uncovered_source_part_001_v2.json')['inputs']['source']['path'])['native_shape']
    prior_bytes=prior_cells[0]*prior_cells[1]*(sum(widths[k] for k in keys)+4)
    rows=[]
    for e in plan['regions']:
        ts=[t for t in tiles if t['initial_region']==e['initial_region']]
        raw=e['buffer_cells']*sum(widths.values());stored=sum(t['payload']['bytes'] for t in ts)
        estimate=4*(raw+prior_bytes)+2*1024**3
        assert estimate<12_000_000_000 and stored<220*1024**2,(e['initial_region'],estimate,stored)
        rows.append(dict(initial_region=e['initial_region'],source_tiles=len(ts),source_tile_bytes=stored,assembled_field_bytes=raw,estimated_peak_bytes=estimate,buffer_cells=e['buffer_cells']))
    # Large region stands alone; other regions are packed below 64 MiB source input.
    batches=[];group=[];size=0
    for row in rows:
        if group and size+row['source_tile_bytes']>64*1024**2:
            batches.append(dict(batch=len(batches)+1,regions=group,source_tile_bytes=size));group=[];size=0
        group.append(row['initial_region']);size+=row['source_tile_bytes']
        if size>64*1024**2:
            batches.append(dict(batch=len(batches)+1,regions=group,source_tile_bytes=size));group=[];size=0
    if group:batches.append(dict(batch=len(batches)+1,regions=group,source_tile_bytes=size))
    save(schedule_path,dict(passed=True,metadata_only=True,plan=r['result']['control'],exports=exports,regions=rows,batches=batches,field_widths=widths,prior_field_bytes=prior_bytes,policy=read(P+'carrand_growth_source_plans_v2.json')['execution']['policy'],scope='Header-based working-allocation estimate with fourfold workspace allowance plus 2 GiB, and measured compressed source bytes. Runtime 12 GB / 1800 s / 256 MiB limits still enforced. Separate saved complete regions; no new fitting targets or erosion admission.'))
    print(json.dumps(dict(batches=batches,source_tile_bytes=sum(t['payload']['bytes'] for t in tiles),estimated_peak_bytes=max(x['estimated_peak_bytes'] for x in rows))));raise SystemExit(0)
schedule=read(schedule_path);batch=next(x for x in schedule['batches'] if x['batch']==a.batch)
cfg=read(P+'carrand_growth_source_plans_verified_v2.json');cfg['inputs']['all_plans']=r['result']['control']
v,vr=passed('carrand_growth_source_plans_verified_v2');cfg['inputs']['plan_verification']=v['result']['control']
cfg['execution']['prerequisites'].append(dict(stage='source_masks_independently_verified',receipt=vr,control=v['result']['control']))
cfg['inputs']['verification_schedule']=ref(schedule_path);cfg['parts']=exports;cfg['selected_regions']=batch['regions'];cfg['batch']=a.batch
cfg['region_worker']=ref(T+'verify_carrand_fit_region_source_v5.py');module='verify_carrand_growth_source_batch_v1';stem='carrand_growth_source_batch_%02d_verified_v1'%a.batch
deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
old=read(P+'carrand_texture_numeric_sources_verified_v1.json')
for r in read(old['inputs']['provenance_dependencies']['path'])['sources']:
    if r['path'] in sources:assert sources[r['path']]['sha256']==r['sha256']
    sources[r['path']]=r
for name in ('prepare_carrand_growth_source_verification_v1','verify_carrand_growth_source_batch_v1','verify_carrand_fit_region_source_v5'):
    sources[T+name+'.py']=ref(T+name+'.py')
deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),algorithm_signature='carrand-growth-source-equations-v1|'+cfg['region_worker']['sha256'])
validate_policy(cfg);save(P+stem+'.json',cfg);print(json.dumps(dict(report=E+stem+'.json',regions=batch['regions'])))
