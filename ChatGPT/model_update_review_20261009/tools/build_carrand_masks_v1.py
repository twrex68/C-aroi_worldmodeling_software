"""Bounded four-lake semantic mask candidate; no terrain or water solve."""
import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import importlib.metadata
import json
import math
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

import inventory_carrand_v4 as inventory
from inventory_carrand_v4 import (ROOT, PKG, load_json, file_identity, write_new_json,
    JobLimits, directory_usage, WindowsJob, ExclusiveRunLock, snapshot_source, snapshot_config)

PROFILE=PKG/'profiles/carrand_individual_masks_v1.json'


def resolve(cfg):
    ledger=load_json(ROOT/'v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json')['entries']
    paths={}
    for name,rel in cfg['inputs'].items():
        p=ROOT/rel
        if not p.is_file():
            e=ledger.get(str(p.parent))
            if not e or e['status']!='moved': raise ValueError('Missing dependency '+str(p))
            p=Path(e['dst'])/p.name
            if file_identity(p)['sha256']!=e['sha256'][p.name]: raise ValueError('Relocated identity mismatch')
        paths[name]=p
    return paths


def split(crop,cfg,shift=0):
    import numpy as np
    from scipy import ndimage as ndi
    y0,y1,x0,x1=cfg['crop_bbox_y0_y1_x0_x1']
    water=crop['lake_id']==1; cuts=np.zeros(water.shape,dtype=bool)
    for c in cfg['proposed_mouth_cuts']:
        a,b=c['span']; at=c['at']+shift
        if c['axis']=='row': cuts[at-y0,a-x0:b-x0+1]=True
        else: cuts[a-y0:b-y0+1,at-x0]=True
    lab,n=ndi.label(water & ~cuts,structure=np.ones((3,3),bool))
    result=np.zeros(water.shape,dtype=np.uint8); result[water]=7
    seed_labels=[]
    for lake in cfg['lakes'][:3]:
        y,x=lake['seed_yx']; label=int(lab[y-y0,x-x0])
        if not label or label in seed_labels: raise ValueError('Lake cuts fail distinct seed membership')
        seed_labels.append(label); result[lab==label]=lake['code']
    y,x=cfg['connector_seed_yx']; junction=int(lab[y-y0,x-x0])
    if not junction or junction in seed_labels: raise ValueError('Connector not separated')
    result[(lab==junction)|(cuts&water)]=5
    result[crop['lake_id']==3]=4
    del lab
    # Only the authored channel component that touches the Saral-Carrand corridor.
    cl,n=ndi.label(crop['cls']==3,structure=np.ones((3,3),bool))
    # Find the nearest mapped channel pixel to its documented corridor seed; do not assume it lies exactly on ink.
    y,x=cfg['saral_reach_seed_yx']; yy,xx=np.nonzero(cl[max(0,y-y0-20):y-y0+21,max(0,x-x0-20):x-x0+21])
    if not yy.size: raise ValueError('Saral corridor seed has no mapped channel nearby')
    iy,ix=int(yy[0])+max(0,y-y0-20),int(xx[0])+max(0,x-x0-20)
    channel=int(cl[iy,ix]); selected=cl==channel
    if np.any(selected & (result>0)): raise ValueError('Channel/lake membership overlap')
    result[selected]=6
    return result


def area_stats(mask,cfg,frame,world):
    import numpy as np
    y0,y1,x0,x1=cfg['crop_bbox_y0_y1_x0_x1']; t=frame.transform
    factor=world.planet.radius_m**2*(math.pi/180)**2*abs(t[1]*t[5]-t[2]*t[4])*float(np.sinc(t[4]/360)*np.sinc(t[5]/360))
    sums={i:[] for i in range(1,8)}; counts={i:0 for i in sums}
    for row in range(0,mask.shape[0],64):
        m=mask[row:row+64]; phi=t[3]+t[4]*np.arange(x0,x1)[None,:]+t[5]*np.arange(y0+row,y0+row+len(m))[:,None]
        area=factor*np.cos(np.radians(phi))
        if np.any((m>0)&(np.abs(phi)+(abs(t[4])+abs(t[5]))/2>90)): raise ValueError('Off-sphere pilot water')
        for i in sums:
            match=m==i; counts[i]+=int(match.sum()); sums[i].append(float(np.sum(area,where=match,dtype=np.float64)))
    return {str(i):{'cells':counts[i],'area_km2':math.fsum(sums[i])/1e6} for i in sums}


def render(mask,crop,cfg,stats,report):
    import numpy as np
    from PIL import Image,ImageDraw,ImageFont
    y0,y1,x0,x1=cfg['crop_bbox_y0_y1_x0_x1']; left,top,scale=72,112,2
    palette={1:(51,128,194),2:(30,158,131),3:(123,103,187),4:(52,165,194),5:(239,168,54),6:(219,107,50),7:(240,45,90)}
    rgb=np.full(((y1-y0+1)//2,(x1-x0+1)//2,3),(230,224,206),np.uint8)
    rgb[crop['land_final'][::2,::2]==0]=(211,225,237)
    for k,c in palette.items(): rgb[mask[::2,::2]==k]=c
    width=1920; height=1445
    im=Image.new('RGB',(width,height),'white'); im.paste(Image.fromarray(rgb),(left,top)); d=ImageDraw.Draw(im)
    ft=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',31); f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',21); sm=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17)
    d.text((left,15),'Four lakes, one connected system',font=ft,fill=(25,41,57))
    d.text((left,55),'CANDIDATE MASK BOUNDARIES  |  separate lake levels remain unresolved  |  no terrain changed',font=f,fill=(151,73,18))
    def xy(y,x): return (left+(x-x0)/scale,top+(y-y0)/scale)
    for x in range(2200,x1,400):
        u,v=xy(y0,x); d.text((u-20,top-25),str(x),font=sm,fill='black')
    for y in range(1200,y1,400):
        u,v=xy(y,x0); d.text((15,v-8),str(y),font=sm,fill='black')
    for lake in cfg['lakes']:
        y,x=lake['seed_yx']; u,v=xy(y,x); label=lake['name']; bb=d.textbbox((u+9,v-27),label,font=f)
        d.rectangle((bb[0]-3,bb[1]-3,bb[2]+3,bb[3]+3),fill='white'); d.text((u+9,v-27),label,font=f,fill='black'); d.ellipse((u-4,v-4,u+4,v+4),fill='black')
    for i,c in enumerate(cfg['proposed_mouth_cuts'],1):
        a,b=c['span']; at=c['at']; ends=[xy(at,a),xy(at,b)] if c['axis']=='row' else [xy(a,at),xy(b,at)]
        d.line(ends,fill=(155,22,48),width=3); u,v=ends[1]; d.text((u+5,v-8),f'P{i}',font=sm,fill=(155,22,48))
    # R138 registered site and explicit course, kept separate from the old outlet.
    a=xy(1543.648,4605.556); b=xy(1596.09,4605.556)
    d.line((a,b),fill=(190,30,38),width=5); d.text((a[0]+8,a[1]-18),'R138 falls',font=sm,fill=(155,22,48))
    rx=1490; yy=118
    for lake in cfg['lakes']:
        code=lake['code']; d.rectangle((rx,yy,rx+22,yy+22),fill=palette[code]); d.text((rx+34,yy-1),lake['name'],font=f,fill='black')
        d.text((rx+34,yy+27),f"{stats[str(code)]['area_km2']:,.0f} km² candidate",font=sm,fill=(55,65,76)); yy+=83
    lines=['Each lake has its own:', 'mask, surface, bed, storage,', 'forcing and water ledger.', '', 'Gold: connecting-water network.', 'Orange: Saral–Carrand reach.', 'These are not lake surfaces.', '', 'P1–P3: proposed mouth sections.', 'Cut pixels remain water.', 'No physical dam or sill is inserted.', '', 'Features and grades on each reach', 'must be resolved individually.', 'Connections do not imply one level.', '', 'R139: each lake and its plain', 'must respect the ≥500 m floor.', 'Do not copy the old 84.5 m level.', '', 'Native v17d footprint retained.', 'Lake + connector coverage is exact.', 'Catchments and beds not solved.']
    for line in lines: d.text((rx,yy),line,font=sm,fill=(35,45,57)); yy+=25
    d.text((left,1304),'Boundary proposals follow the drawn basins and constrictions; R16/R17 name assignments retained. Axes: native columns / rows; north up.',font=sm,fill=(35,45,57))
    d.text((left,1336),'Areas use native spherical footprints. Display samples every second cell and is not a hydraulic mesh. Exact author visual review is pending.',font=sm,fill=(35,45,57))
    d.text((left,1374),'Saral → Carrand is documented. Northern connections and the R138 outlet need separate, direction-aware feature and level contracts.',font=sm,fill=(35,45,57))
    p=report.with_name('CARRAND_INDIVIDUAL_LAKES_v1.png'); im.save(p); return p


def worker(report):
    import numpy as np
    from scipy import ndimage as ndi
    cfg=load_json(PROFILE); paths=resolve(cfg)
    identities={k:{'path':str(p),**file_identity(p)} for k,p in paths.items()}
    receipt=load_json(paths['crop_receipt'])
    if not receipt['passed'] or file_identity(paths['crop'])!=receipt['result']['result']['detail']['artifacts']['native_crop.npz']: raise ValueError('Crop receipt mismatch')
    for key in ('spatial','control'):
        if not load_json(paths[key])['passed']: raise ValueError('Failed prerequisite '+key)
    with np.load(paths['crop'],allow_pickle=False) as src: crop={k:src[k] for k in ('lake_id','cls','land_final')}
    world,frame=inventory.geometry(load_json(ROOT/cfg['geometry_profile']))
    mask=split(crop,cfg); stats=area_stats(mask,cfg,frame,world)
    combined=np.isin(crop['lake_id'],(1,3)); lake_union=np.isin(mask,(1,2,3,4,5,7))
    if not np.array_equal(combined,lake_union): raise ValueError('Inherited water footprint changed')
    if stats['7']['cells']: raise ValueError('Unassigned water fragments: '+str(stats['7']))
    adjacency=set()
    for a,b in ((mask[:-1],mask[1:]),(mask[:,:-1],mask[:,1:])):
        match=(a>0)&(b>0)&(a!=b)
        for pair in np.unique(np.stack((a[match],b[match]),axis=1),axis=0): adjacency.add(tuple(sorted(int(v) for v in pair)))
    required={(1,5),(2,5),(3,5),(1,6),(4,6)}
    if adjacency!=required: raise ValueError('Unexpected four-neighbor port adjacency '+str(adjacency))
    connected={}
    for lake in cfg['lakes']:
        lab,n=ndi.label(mask==lake['code'],structure=np.ones((3,3),bool)); connected[lake['id']]=int(n); del lab
        if n!=1: raise ValueError('Disconnected lake mask '+lake['id'])
    sensitivity={}
    for delta in (-cfg['boundary_sensitivity_shift_cells'],cfg['boundary_sensitivity_shift_cells']):
        shifted=split(crop,cfg,delta); sensitivity[str(delta)]=area_stats(shifted,cfg,frame,world); del shifted
    # Diagnose missing raise coverage without changing the authoritative saved mask.
    raise_full=np.zeros(mask.shape,dtype=bool); r=np.load(paths['raise_mask'],allow_pickle=False)
    y0,y1,x0,x1=cfg['crop_bbox_y0_y1_x0_x1']; ry0,ry1,rx0,rx1=(1150,3424,2088,4885)
    raise_full[ry0-y0:ry1-y0,:]=r[:,x0-rx0:x1-rx0]
    missing=combined&~raise_full; miss_y,miss_x=np.nonzero(missing)
    missing_rows=[[int(y+y0),int(x+x0)] for y,x in zip(miss_y,miss_x)]
    # Boundary-error area is measured separately from numerical area tolerance.
    missing_stats=area_stats(np.where(missing,mask,0),cfg,frame,world)
    bindings=load_json(paths['bindings']); payloads=[a for a in bindings['assets'] if 'l8_routing_' in a['original_path'] and a['original_path'].replace('\\','/').endswith('_lp/lp_l8.npz')]
    history={}
    for key in ('pass1','pass2'):
        h=load_json(paths[key]); history[key]={k:h.get(k) for k in ('producer','inputs','params','lake_storage','ruled_lakes')}
    spatial=load_json(paths['spatial'])['result']['result']['spatial']
    old_total=math.fsum(v['area_km2'] for v in spatial['lakes'] if v['lake_id'] in (1,3))
    new_total=math.fsum(stats[str(k)]['area_km2'] for k in (1,2,3,4,5))
    relative=abs(new_total-old_total)/old_total
    if relative>1e-12: raise ValueError('Area reconstruction failed')
    artifact=report.with_name('individual_lakes_candidate_v1.npz')
    with artifact.open('xb') as out: np.savez_compressed(out,water_feature_id=mask)
    plate=render(mask,crop,cfg,stats,report)
    for k,p in paths.items():
        if file_identity(p)!={v:identities[k][v] for v in ('sha256','bytes')}: raise ValueError('Input changed')
    write_new_json(report,dict(schema='carrand-individual-mask-result-v1',passed=True,solve_ready=False,
        author_visual_approval=False,status=cfg['status'],identities=identities,geometry=asdict(frame),
        classes=cfg['classes'],lakes=cfg['lakes'],crop_bbox_y0_y1_x0_x1=cfg['crop_bbox_y0_y1_x0_x1'],
        proposed_mouth_cuts=cfg['proposed_mouth_cuts'],area_by_code=stats,boundary_sensitivity=sensitivity,
        exact_water_union_preserved=True,area_reconstruction_relative=relative,connected_components_8=connected,
        adjacency_4=sorted(adjacency),overlap_cells=0,unassigned_cells=0,
        raise_missing={'cells':len(missing_rows),'area_by_code':missing_stats,'native_yx':missing_rows},
        history=history,prior_payload_audit=payloads,
        payload_audit_scope='Saved header/hash evidence only; no current hydrology payload or receiver/catchment validation',
        artifacts={p.name:file_identity(p) for p in (artifact,plate)},
        current_levels={lake['id']:None for lake in cfg['lakes']},
        current_level_policy='Each lake individually level; no shared elevation constraint. >=500m per R138/R139. Bed and connector grades unresolved.'))


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--report',type=Path,required=True); ap.add_argument('--worker',action='store_true',help=argparse.SUPPRESS)
    args=ap.parse_args()
    if args.report.exists(): ap.error('Fresh evidence path required')
    if args.worker:
        try: worker(args.report); return 0
        except Exception: write_new_json(args.report,{'passed':False,'error':traceback.format_exc()}); return 1
    cfg=load_json(PROFILE); policy=load_json(ROOT/cfg['policy']); limits=asdict(JobLimits(**policy['limits']))
    if policy['automatic_retry'] or not policy['serial_jobs'] or limits['max_attempts']!=1: ap.error('Policy mismatch')
    report=args.report.resolve(); work=report.with_suffix('.work'); work.mkdir(parents=True,exist_ok=False)
    if shutil.disk_usage(work).free<limits['min_free_bytes']: ap.error('Disk floor')
    source=[Path(__file__),Path(inventory.__file__)]+sorted(PKG.glob('*.py'))
    config=[PROFILE,ROOT/cfg['policy'],ROOT/cfg['geometry_profile'],PKG/'profiles/cearoi_v1.json',PKG/'profiles/cearoi_registration_reference_v1.json',ROOT/'v3_new_world/modeling/registry/COLD_MOVE_LEDGER_20261003.json']
    identities=[{'path':str(p.relative_to(ROOT)),**file_identity(p)} for p in source+config]
    snapshots=[snapshot_source(p,PKG/'evidence/source_store') for p in source]+[snapshot_config(p,PKG/'evidence/config_store') for p in config]
    runtime={'python':sys.version,'executable_identity':file_identity(Path(sys.executable)),'packages':{p:importlib.metadata.version(p) for p in ('numpy','scipy','Pillow')}}
    argv=[sys.executable,'-B',str(Path(__file__).resolve()),'--worker','--report',str(work/'worker.json')]
    env={k:v for k,v in os.environ.items() if k.upper() not in {'PYTHONPATH','PYTHONHOME','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'}}
    env.update(PYTHONNOUSERSITE='1',PYTHONHASHSEED='0',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    write_new_json(work/'start.json',dict(argv=argv,identities=identities,snapshots=snapshots,runtime=runtime,limits=limits))
    start=time.perf_counter(); reason=None
    with ExclusiveRunLock(PKG/'evidence/host_serial.lock'), WindowsJob(memory_bytes=limits['memory_bytes'],process_limit=limits['process_limit'],cpu_count=limits['cpu_count']) as job:
        job.start(argv,cwd=ROOT,environment=env)
        while True:
            account=job.accounting(); code=job.exit_code()
            if code is not None and account['active_processes']==0: break
            if time.perf_counter()-start>limits['wall_seconds']: reason='Wall limit'
            elif directory_usage(work,max_files=limits['max_files'])>limits['output_bytes']: reason='Output limit'
            elif shutil.disk_usage(work).free<limits['min_free_bytes']: reason='Disk floor'
            if reason: job.terminate(); break
            time.sleep(limits['poll_seconds'])
        if reason: job.wait_stopped(seconds=5)
        account=job.accounting(); code=job.exit_code()
    changed=[r['path'] for r in identities if file_identity(ROOT/r['path'])!={k:r[k] for k in ('sha256','bytes')}]
    result=load_json(work/'worker.json') if (work/'worker.json').exists() else None
    passed=code==0 and not reason and not changed and account['active_processes']==0 and result and result['passed']
    write_new_json(report,dict(schema='bounded-carrand-mask-build-v1',written_utc=datetime.now(timezone.utc).isoformat(),passed=bool(passed),solve_ready=False,
        seconds=time.perf_counter()-start,accounting=account,exit_code=code,reason=reason,changed=changed,identities=identities,runtime=runtime,limits=limits,result=result))
    print(json.dumps({'passed':bool(passed),'seconds':time.perf_counter()-start,'reason':reason,'active':account['active_processes']}))
    return 0 if passed else 1


if __name__=='__main__': raise SystemExit(main())
