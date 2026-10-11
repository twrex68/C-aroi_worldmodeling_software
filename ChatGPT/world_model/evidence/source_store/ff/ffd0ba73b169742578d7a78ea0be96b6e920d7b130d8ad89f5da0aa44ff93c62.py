"""Certify island/canyon precedence and unrestricted regional family donors."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import inspect_carrand_source_support_v1 as reader
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regional_context_v1.json'


def regional_mask(raw,before,target):
    return (target['region_m']>.01) & (raw['lake_id']==0) & ~before['source_protect'] & np.isin(raw['cls'],(6,8,9,12)) & np.isin(before['upl_type_before_islands_regions'],(0,2))


def separated(a,b,n=0):
    return a[1]+n<=b[0] or b[1]+n<=a[0] or a[3]+n<=b[2] or b[3]+n<=a[2]


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ctx=load_json(paths['context']);prior=load_json(paths['fields']);targets=load_json(paths['targets']);support=load_json(paths['support'])
    inventory=load_json(paths['inventory']);args=load_json(paths['args'])['sheets']['lp']['stageC']['args'];checks=[]
    checks.append(dict(check='original_islands_enabled_canyons_absent',passed='--island-uplands' in args and '--island-contract' in args and '--canyons' not in args))
    checks.append(dict(check='original_inventory_bound',passed=Path(args[args.index('--island-contract')+1]).name==paths['inventory'].name and 'island_inventory_20260926_v2' in args[args.index('--island-contract')+1]))
    rows=[r for r in inventory['islands'] if r['sheet']=='lp'];body_reports=[];active=[]
    for win in ctx['windows']:
        name=win['id'];raw=families.payload(win);before=families.payload(next(r for r in prior['windows'] if r['id']==name));target=families.payload(next(r for r in targets['windows'] if r['id']==name))
        for key in ('legacy_land','inventory_land'):
            component=ctx['components'][key];records={r['label']:r for r in component['records']}
            for label in win['component_labels'][key]:
                r=records[label]
                if key=='legacy_land':
                    reason='complete dominant mainland' if r['px']>component['pixels']/2 else 'fewer than 12 native cells'
                    excluded=r['px']>component['pixels']/2 or r['px']<12
                elif r['px']<3:
                    excluded=True;reason='fewer than 3 possible contract cells'
                else:
                    # Neither exact nor fallback inventory matching can accept
                    # this complete body: both require equal or within-5% size.
                    excluded=all(abs(r['px']-q['px'])>.05*max(q['px'],1) for q in rows)
                    reason='no inventory row can satisfy exact or fallback pixel-count match'
                body_reports.append(dict(window=name,kind=key,body=label,px=r['px'],excluded=excluded,reason=reason))
                checks.append(dict(check=f'{name}_{key}_{label}_excluded',passed=excluded))
        checks.append(dict(check=name+'_no_pass_col_cells',passed=not bool((raw['cls']==7).any())))
        rc=regional_mask(raw,before,target)
        if rc.any():active.append(dict(win,rc=rc))
        for label in win['component_labels']['lone_stamp']:
            r=next(r for r in ctx['components']['lone_stamp']['records'] if r['label']==label)
            ok=all(separated(r['bbox'],b['native_bbox'],3) for b in support['all_region_bounds'])
            checks.append(dict(check=f'{name}_complete_lone_{label}_no_regional_contact',passed=ok))
    if [w['id'] for w in active]!=['carrand_feature_shore']:raise ValueError('Unexpected regional scope')
    h,w=ctx['native_shape'];halo=320;boxes=[[r['bbox'][0]-halo,r['bbox'][1]+halo,r['bbox'][2]-halo,r['bbox'][3]+halo] for r in active]
    builder=context.Components(w,boxes);ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    source=context.Members({'cls':(paths['partition'],'cls')});classes=[np.empty((b[1]-b[0],b[3]-b[2]),np.uint8) for b in boxes]
    for y in range(0,h,96):
        n=min(96,h-y);cls=source.rows(n)['cls'];rr=ref[y:y+n];builder.add(cls==5,y,rr,rr)
        for b,out in zip(boxes,classes):
            ya,yb=max(y,b[0]),min(y+n,b[1])
            if ya<yb:out[ya-b[0]:yb-b[0]]=cls[ya-y:yb-y,b[2]:b[3]]
    source.close();stats,labels=builder.finish([0,h,0,w]);del source,builder,ref
    prov=load_json(paths['provinces']);dy,dx=prov['dy_km'],prov['dx_km'];api=families.source_api(paths['source'])
    ruled={r['range_id']:r['family_code'] for r in load_json(paths['ruled'])['ranges'] if r['sheet']=='lp'}
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    records=[]
    for win,b,cls,lab in zip(active,boxes,classes,labels):
        sy,sx=win['bbox'][1]-win['bbox'][0],win['bbox'][3]-win['bbox'][2];inner=(slice(halo,halo+sy),slice(halo,halo+sx))
        dist,(ny,nx)=ndi.distance_transform_edt(cls!=5,return_indices=True);ny=ny[inner]+b[0];nx=nx[inner]+b[2]
        checks.append(dict(check=win['id']+'_unrestricted_nearest_certified',passed=float(dist[inner][win['rc']].max())<halo+1,max_distance_px=float(dist[inner][win['rc']].max()),omitted_lower_bound_px=halo+1))
        py,px=int(np.ceil(400/dy))+2,int(np.ceil(400/dx))+2
        qb=[max(0,int(ny.min())-py),min(h,int(ny.max())+py+1),max(0,int(nx.min())-px),min(w,int(nx.max())+px+1)]
        cc=reader.member_crops(paths['partition'],'cls',[qb])[0];owner=reader.member_crops(paths['ranges'],'owner',[qb])[0]
        near=families.within_reach(cc,owner,ruled,dy,dx,400.);iy,ix=ny-qb[0],nx-qb[2]
        df=families.block_lookup(district,ny,nx);fallback=np.where(np.isin(df,api['MOUNTAIN_FAMILY_CODES']),df,1)
        fam=np.where(near['within_range_reach'][iy,ix],near['nearest_family'][iy,ix],fallback).astype(np.uint8)
        checks.append(dict(check=win['id']+'_family_query_support',passed=min(py*dy,px*dx)>400))
        dest=report.with_name(win['id']+'_regional_context.npz')
        with dest.open('xb') as f:np.savez_compressed(f,eligible_region=win['rc'],nearest_lone_y=ny,nearest_lone_x=nx,nearest_lone_family=fam,nearest_lone_component=lab[ny-b[0],nx-b[2]],native_bbox=np.asarray(win['bbox'],np.int32))
        records.append(dict(id=win['id'],bbox=win['bbox'],context_bbox=b,active_cells=int(win['rc'].sum()),source_lone_ids=np.unique(lab[ny-b[0],nx-b[2]][win['rc']]).tolist(),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_REGIONAL_CONTEXT_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,island_exclusions=body_reports,no_pilot_pass_cells=True,pilot_lone_regional_prominence_unchanged=True,complete_lone_components=stats['n_components'],random_canyon_source_enabled=False,approved_saral_and_northern_channels_unchanged=True,fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,context=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(families.__file__),Path(reader.__file__))))
