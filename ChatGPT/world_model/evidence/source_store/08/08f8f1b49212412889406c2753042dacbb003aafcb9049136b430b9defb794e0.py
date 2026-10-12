"""Actual fjord source geometry for complete contact-mountain source domains."""
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read, arrays
import carrand_fjord_source_v1 as adapter
import inspect_carrand_source_support_v1 as crops

PROFILE=PKG/'profiles/carrand_contact_fjord_geometry_v3.json'


def source_signature(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    branch=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='a.fjord_regions')
    constants=[n for n in tree.body if isinstance(n,ast.Assign) and any(
        isinstance(t,ast.Name) and t.id in ('FJ_MEAN','FJ_PEAK')
        for target in n.targets for t in ast.walk(target))]
    names={t.id for n in constants for target in n.targets for t in ast.walk(target) if isinstance(t,ast.Name)}
    assert names=={'FJ_MEAN','FJ_PEAK'}
    return ast.dump(ast.Module([*constants,branch],[]),include_attributes=False)


def smoothstep(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)


def geometry(win,density,axis,peak,paths,shape,dy,dx,gy,gx):
    h,w=shape;b=win['bbox'];py=max(256,int(np.ceil(150./dy))+2);px=max(256,int(np.ceil(150./dx))+2)
    box=[max(0,b[0]-py),min(h,b[1]+py),max(0,b[2]-px),min(w,b[3]+px)]
    cls=crops.member_crops(paths['partition'],'cls',[box])[0]
    lake=crops.member_crops(paths['partition'],'lake_id',[box])[0]
    district=crops.member_crops(paths['districts'],'lp',[box])[0]
    water=np.isin(cls,(0,1,2))|(lake>0);nonreg=~water&(district==0)
    sy,sx=slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2])
    regmask=(district[sy,sx]>0)&~water[sy,sx]
    assert np.all(np.isin(district,(0,1))), 'Unexpected authored district ID'
    omitted_km=min((b[0]-box[0]+1)*dy,(box[1]-b[1]+1)*dy,
                   (b[2]-box[2]+1)*dx,(box[3]-b[3]+1)*dx)
    if nonreg.any():
        dist=ndi.distance_transform_edt(~nonreg,sampling=(dy,dx))[sy,sx]
        taper=np.where(regmask,smoothstep(dist/150.),0.).astype(np.float32)
    else:taper=regmask.astype(np.float32)
    assert water.any(), 'Water distance requires a real donor'
    dpix,(ny,nx)=ndi.distance_transform_edt(~water,return_indices=True)
    maximum=float(dpix[sy,sx].max())
    omitted_px=min(b[0]-box[0]+1,box[1]-b[1]+1,b[2]-box[2]+1,box[3]-b[3]+1)
    yy,xx=np.mgrid[b[0]:b[1],b[2]:b[3]]
    dwat=np.hypot((yy-(ny[sy,sx]+box[0]))*gy[yy],(xx-(nx[sy,sx]+box[2]))*gx[yy]).astype(np.float32)
    local_y=np.arange(sy.start,sy.stop)[:,None];local_x=np.arange(sx.start,sx.stop)[None,:]
    omitted_distance=np.minimum(np.minimum(local_y+1,water.shape[0]-local_y),
                                np.minimum(local_x+1,water.shape[1]-local_x))
    distance_margin=omitted_distance-dpix[sy,sx]
    checks=dict(complete_taper_support=omitted_km>150.,complete_nearest_water=bool(np.all(distance_margin>0)))
    t=np.where(regmask,adapter.coordinate_t(axis,gy,gx,b),0.).astype(np.float32)
    out=dict(region=regmask.astype(np.uint8),t=t,w=taper,water_distance_km=dwat,
             stamp_density_normalized=density/max(peak,1e-6),native_bbox=np.asarray(b,np.int32))
    return out,checks,dict(halo_bbox=box,omitted_cell_lower_bound_km=float(omitted_km),
        maximum_water_distance_px=maximum,omitted_cell_lower_bound_px=omitted_px, minimum_cellwise_water_support_margin_px=float(distance_margin.min()))


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);old=read(cfg['inputs']['previous_geometry'])
    oldsupport=read(cfg['inputs']['previous_support']);geom=read(cfg['inputs']['provinces'])
    shape=support['native_shape'];dy,dx=geom['dy_km'],geom['dx_km'];px=(dy+dx)/2
    assert oldsupport['native_shape']==shape and len(oldsupport['complete_regions'])==1
    reg=oldsupport['complete_regions'][0]
    assert reg['district_label']==1 and reg['source_region_id']==1
    # Reuse the previously verified whole-region axis only with identical
    # source rasters, geometry and producer; never fit a local-crop axis.
    for key in ('partition','districts','transform','erosion_metric','fjord_producer'):
        assert old['inputs'][key]['sha256']==cfg['inputs'][key]['sha256'],key
    axis=old['axis'];checks={'complete_region_axis_bound':axis['cells']==reg['cells'],
        'current_fjord_source_branch_and_targets_exact':source_signature(paths['source'])==source_signature(paths['previous_source'])}
    assert checks['current_fjord_source_branch_and_targets_exact']
    gy,gx=adapter.metric_rows(paths['transform'],paths['erosion_metric'],shape)
    oldwin=old['windows'][0];assert oldwin['id']=='osul_shore'
    wins=support['domains']+[oldwin]
    dens,peak=adapter.density_windows(paths['partition'],shape,15./px,[r['bbox'] for r in wins])
    checks['full_native_density_normalization_exact']=peak==old['stamp_density_global_max'] and 15./px==old['stamp_density_sigma_px']
    outputs=[];records=[]
    for win,density in zip(wins,dens):
        a,local,metrics=geometry(win,density,axis,peak,paths,shape,dy,dx,gy,gx)
        checks.update({win['id']+'_'+k:bool(v) for k,v in local.items()})
        if win['id']=='osul_shore':
            before=arrays(win['payload'])
            checks['earlier_osul_geometry_exact']=all(np.array_equal(v,before[k]) for k,v in a.items())
            continue
        raw=arrays(win['payload']);cls=raw['cls'];lid=raw['lake_id'];bits=raw['raw_protect']
        prot=((bits&np.uint8(0xbf))>0)|np.isin(cls,(0,1,2,3))|(lid>0)
        eligible=(a['region']>0)&~prot&np.isin(cls,(6,8,9,11,12))
        a['eligible_fjord']=eligible
        checks[win['id']+'_eligibility_matches_source_survey']=int(eligible.sum())==win['eligible_fjord_cells']
        checks[win['id']+'_profile_coordinates_bounded']=bool(np.all(np.abs(a['t'])<=1) and np.all((a['w']>=0)&(a['w']<=1)))
        targets=[]
        for cid in win['target_components']:
            src=next(r for r in support['components']['lone_stamp']['records'] if r['label']==cid)
            mask=raw['lone_stamp_label']==cid
            # The unmodified PCHIP peak is <=2500 m on |t|<=1 and w<=1;
            # it therefore cannot raise these whole-component source summits.
            unchanged=src['reference_max']>2500. and int(mask.sum())==src['px']
            checks['target_'+str(cid)+'_fjord_summit_bound']=unchanged
            targets.append(dict(component=cid,reference_summit_m=src['reference_max'],
                fjord_cells=int(np.count_nonzero(mask&(a['region']>0))),
                unchanged_by_initial_fjord_summit_rule=unchanged,
                later_stamp_base_rise_and_current_datum_pending=True))
        outputs.append(a);records.append(dict(id=win['id'],bbox=win['bbox'],**metrics,
            eligible_cells=int(eligible.sum()),targets=targets))
    assert all(checks.values()),checks
    for rec,a in zip(records,outputs):
        dest=report.parent/(rec['id']+'_fjord_geometry_v3.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**a)
        rec['payload']=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    out=report.parent/'CARRAND_CONTACT_FJORD_GEOMETRY_v3.json'
    write_new_json(out,dict(passed=True,checks=checks,inputs=cfg['inputs'],axis=axis,
        stamp_density_global_max=peak,stamp_density_sigma_px=15./px,domains=records,
        scope='Fresh fjord profile coordinates, coastal distance, inland taper and globally normalized stamp density for complete contact source domains. Earlier Osul geometry replays exactly. Current source heights, later base-rise/datum carry and driver terrain are not yet built.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    local=Path(__file__).parent;seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=local/(name.split('.')[0]+'.py')
                if child.exists() and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
