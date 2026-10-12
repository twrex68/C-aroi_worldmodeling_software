"""Bind current exact shore/plain controls, water and IDs to contact source cores."""
import ast
import io
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import build_carrand_fresh_carry_v1 as prior
from inspect_carrand_source_support_v1 import member_crops
from carrand_lake_identity_v1 import migrate

PROFILE=PKG/'profiles/carrand_contact_carry_support_v1.json'


def registered(array,origin,bbox,fill):
    out=np.full((bbox[1]-bbox[0],bbox[3]-bbox[2]),fill,array.dtype)
    y0,y1=max(bbox[0],int(origin[0])),min(bbox[1],int(origin[0])+array.shape[0])
    x0,x1=max(bbox[2],int(origin[1])),min(bbox[3],int(origin[1])+array.shape[1])
    if y0<y1 and x0<x1:out[y0-bbox[0]:y1-bbox[0],x0-bbox[2]:x1-bbox[2]]=array[y0-origin[0]:y1-origin[0],x0-origin[1]:x1-origin[1]]
    return out


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    docs={k:read(cfg['inputs'][k]) for k in ('source','water','calibration','scaffold_control','northern_partition','northern_levels','identities','carry_policy','contract')}
    assert docs['source']['passed'] and docs['water']['passed'] and docs['identities']['passed']
    assert docs['contract']['channel_physical_design']['physical_partition_approved'] and docs['contract']['channel_physical_design']['levels']==cfg['inputs']['northern_levels']
    calibration=arrays(docs['calibration']['payload']);partition=arrays(docs['northern_partition']['payload']);levels=arrays(docs['northern_levels']['payload'])
    with np.load(paths['regional_support'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];old=f['coarse_reference_base_m'];origin=f['native_origin_yx'];shape=f['native_shape']
    origin=tuple(map(int,origin));shape=tuple(map(int,shape));width=shape[1];q=docs['scaffold_control']['parameters']['coarse_step_native_cells']
    cb=docs['calibration']['bbox'];assert cb==[origin[0],origin[0]+shape[0],origin[1],origin[1]+shape[1]]
    assert docs['carry_policy']['parameters']=={'outside_raise_native_cells':32,'control_residual_radius_native_cells':32,'transition_shape':'smoothstep'}
    with np.load(paths['scaffold'],allow_pickle=False) as f:shore=f['native_shore_index'];minimum=f['native_shore_minimum_m']
    raised=np.zeros(shape,bool);a=np.load(paths['raise_mask'],mmap_mode='r',allow_pickle=False);raised[30:,:]=a[:,12:2772];del a
    wins=docs['source']['domains'];local_boxes=[[b[0]-origin[0],b[1]-origin[0],b[2]-origin[1],b[3]-origin[1]] for b in (r['bbox'] for r in wins)]
    land=member_crops(paths['crop'],'land_final',local_boxes)
    rows=[];encoded=[];checks={}
    for win,land_mask in zip(wins,land):
        b=win['bbox'];name=win['id'];source=arrays(win['payload']);water=arrays(next(r for r in docs['water']['domains'] if r['id']==name)['payload'])
        assert not np.any(water['kind']==2),'Fine island land needs its own explicit source consumer'
        assert not np.any(water['bank_contributors']|water['valley_grade_applied']),'Saral controls need their own source priority'
        target=prior.extended_target(coarse,calibration['native_plain_index'],calibration['native_plain_datum_m'],width,shape,b,origin,q,32)
        baseline=prior.sample(old,b,origin,q);blend=prior.raise_blend(raised,b,origin,32)
        wet=water['kind']==1;dry=(land_mask==1)&~np.isin(source['cls'],(0,1,2,3))&(source['legacy_lake_id']==0)&~wet
        floor=np.full(wet.shape,-np.inf,np.float32)
        use=(shore//width>=b[0]-origin[0])&(shore//width<b[1]-origin[0])&(shore%width>=b[2]-origin[1])&(shore%width<b[3]-origin[1])
        floor[shore[use]//width-(b[0]-origin[0]),shore[use]%width-(b[2]-origin[1])]=minimum[use]
        nf=registered(levels['dry_bank_minimum_m'],levels['native_origin_yx'],b,np.nan)
        use=np.isfinite(nf)&dry;floor[use]=np.maximum(floor[use],nf[use])
        extra=np.isfinite(water['minimum_land_m'])&dry;floor[extra]=np.maximum(floor[extra],water['minimum_land_m'][extra])
        northern=registered(partition['feature_code'],partition['native_origin_yx'],b,0)
        identity=migrate(source['legacy_lake_id'],water['kind'],water['feature_id'],northern,docs['identities'])
        active=dry&(blend>0);checks[name+'_all_dry_shore_floors_inside_active_support']=not bool((np.isfinite(floor)&~active).any())
        checks[name+'_target_above_ruled_floor']=bool(np.all(target[active]>=500.))
        checks[name+'_water_and_land_exclusive']=not bool((active&wet).any())
        checks[name+'_lake_id_only_on_current_water']=not bool(((identity['lake_id']>0)&~wet).any())
        pool=np.isin(northern,[11,12,13,15])&wet&(water['feature_id']==5)
        checks[name+'_flowing_northern_water_not_flat_lake']=bool(np.all(identity['lake_id'][wet&(water['feature_id']==5)&~pool]==0))
        out=dict(target_base_m=target,baseline_base_m=baseline.astype(np.float32),eligible_land=active,selected_water=wet,
            water_surface_m=water['water_m'],water_bed_m=water['solid_m'],water_feature_id=water['feature_id'],
            blend_weight=blend,minimum_land_height_m=floor,production_lake_id=identity['lake_id'],
            water_body_code=identity['water_body_code'],lake_identity_active=identity['active'],native_bbox=np.asarray(b,np.int32))
        buf=io.BytesIO();np.savez_compressed(buf,**out);encoded.append(buf.getvalue())
        rows.append(dict(id=name,bbox=b,source=win['payload'],water=next(r for r in docs['water']['domains'] if r['id']==name)['payload'],
            eligible_land_cells=int(active.sum()),selected_water_cells=int(wet.sum()),dry_shore_floor_cells=int(np.isfinite(floor).sum()),
            intermediate_pool_cells=int(pool.sum()),production_lake_counts={str(int(k)):int(v) for k,v in zip(*np.unique(identity['lake_id'][wet],return_counts=True))},
            current_lake_ids=sorted(map(int,np.unique(identity['lake_id'][wet])))))
    assert all(checks.values()),checks
    assert sum(map(len,encoded))<7*1024*1024
    for row,data in zip(rows,encoded):
        dest=report.parent/(row['id']+'_carry_support_v1.npz')
        with dest.open('xb') as f:f.write(data)
        row['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    dest=report.parent/'CARRAND_CONTACT_CARRY_SUPPORT_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=rows,
        scope='Current bank-aware exact native plain controls, approved regional datum, variable shore minima, northern bank floors and distinct water/bed/body/lake identities. No terrain fields rebased or production consumer migrated yet.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
