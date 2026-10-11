"""Finish the source equations on certified interiors of the five pilot windows.

The surrounding 24 cells are input context, never delivered as completed data.
Individual datum carry and full-system plain calibration are subsequent stages.
"""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_source_cores_v3.json'


def finish(before,raw,target,dy,dx,guard=24,stamp_support=None):
    px=(dy+dx)/2;shape=raw['cls'].shape;h,w=shape;core=(slice(guard,h-guard),slice(guard,w-guard))
    rename={'u':'u_shape','k':'k_mult'}
    out={rename.get(k.removesuffix('_before_final_blend'),k.removesuffix('_before_final_blend')):v.copy() for k,v in before.items() if k.endswith('_before_final_blend')}
    out.update(protect=before['source_protect'].copy(),glacial=before['glacial'].copy(),pass_col=before['pass_col'].copy())
    cls=raw['cls'];water=np.isin(cls,(0,1,2))|(raw['lake_id']>0);stamp=np.isin(cls,(4,5));mtn=np.isin(cls,(4,5,6));upl=out['upl_type']>0
    blend=(~out['protect'])&(~mtn)&(~upl);sigma=12/px;radius=int(4*sigma+.5)
    if guard<radius:raise ValueError('Insufficient family-blend support')
    for key in ('acc_crit_km2','d_mult','k_mult','z_start'):
        blurred=ndi.gaussian_filter(out[key].astype(float),sigma)
        out[key]=np.where(blend,blurred,out[key]).astype(out[key].dtype)
    checks=[dict(check='family_blend_support',passed=guard>=radius,required_halo=radius,available_halo=guard)]
    source=upl&~stamp&~water;near=np.zeros(shape,bool);nominal=np.zeros(shape,float);applied=np.zeros(shape,float);needed=np.zeros(shape,bool)
    coremask=np.zeros(shape,bool);coremask[core]=True
    if (stamp&coremask).any():
        if stamp_support is None:raise ValueError('Expanded stamp support required')
        src=stamp_support['upland_source'];unknown=stamp_support['unknown_source'];eh,ew=src.shape
        ey=(eh-h)//2;ex=(ew-w)//2;cut=(slice(ey,ey+h),slice(ex,ex+w))
        distance,(yy,xx)=ndi.distance_transform_edt(~src,sampling=(dy,dx),return_indices=True)
        gy,gx=np.indices(src.shape);omitted=np.minimum.reduce(((gy+1)*dy,(eh-gy)*dy,(gx+1)*dx,(ew-gx)*dx))
        if unknown.any():omitted=np.minimum(omitted,ndi.distance_transform_edt(~unknown,sampling=(dy,dx)))
        near=stamp&(distance[cut]<=10.);sg=5/px;rad=int(4*sg+.5)
        extended_targets=np.zeros(src.shape,bool);extended_targets[cut]=near&coremask
        needed=ndi.maximum_filter(extended_targets.astype(np.uint8),size=2*rad+1)>0
        checks.append(dict(check='stamp_near_classification_support',passed=bool(np.all(omitted[cut][stamp&coremask]>10.))))
        checks.append(dict(check='stamp_smoothing_support',passed=guard>=rad,required_halo=rad))
        checks.append(dict(check='every_needed_nearest_upland_certified',passed=bool(np.all(distance[needed]<omitted[needed])),needed_cells=int(needed.sum()),min_distance_margin_km=float(np.min(omitted[needed]-distance[needed])) if needed.any() else None))
        if not all(c['passed'] for c in checks):raise ValueError('Expanded support insufficient: '+str(checks))
        rise=np.zeros(src.shape,float);rise[src]=np.maximum(stamp_support['ceiling'][src].astype(float)-stamp_support['reference_m'][src].astype(float),0.)
        smooth=ndi.gaussian_filter(rise[yy,xx],sg)[cut];nominal[near]=np.maximum(smooth[near],0.)
        old=out['ceiling'][stamp].astype(float);new=np.where(old>=8424.,old,np.minimum(old+nominal[stamp],8424.));applied[stamp]=new-old
        out['ceiling'][stamp]=new;out['z_start'][stamp]=np.minimum(out['z_start'][stamp].astype(float)+applied[stamp],8424.)
        out['lone_target'][cls==5]=out['ceiling'][cls==5]
    out['outlets']=np.isin(cls,(0,1,2)) # All five pilot windows are strictly internal to the native sheet.
    out['outlets'] &= ~(out['protect']&~np.isin(cls,(0,1,2)))
    out.update(fjord_intensity=np.zeros(shape,np.float32),canyon_trunk=np.zeros(shape,bool),canyon_base=np.zeros(shape,np.float32),canyon_h=np.zeros(shape,np.float32),region_m=target['region_m'],region_id=target['region_id'])
    cropped={k:v[core].copy() for k,v in out.items()}
    cropped.update(cls=cls[core],legacy_lake_id=raw['lake_id'][core],reference_m=raw['reference'][core],stamp_base_nominal_rise_m=nominal[core].astype(np.float32),stamp_base_applied_rise_m=applied[core].astype(np.float32))
    stats=dict(blend_cells=int(blend[core].sum()),stamp_cells=int(stamp[core].sum()),stamp_near_upland_cells=int(near[core].sum()),risen_stamp_cells=int((applied[core]>1e-6).sum()),max_stamp_rise_m=float(applied[core].max()),planetary_cap_bind_cells=int(((applied+1e-6<nominal)&near&coremask).sum()))
    return cropped,checks,stats


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items()};checks=[];records=[];g=docs['provinces'];guard=24
    if not docs['verification']['result']['passed']:raise ValueError('Regional verification failed')
    if not all(c['passed'] for c in docs['stamp_support']['checks']):raise ValueError('Stamp support failed')
    for win in docs['fields']['windows']:
        name=win['id'];before=families.payload(win);raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));t=families.payload(next(r for r in docs['targets']['windows'] if r['id']==name))
        support_row=next((r for r in docs['stamp_support']['windows'] if r['id']==name),None)
        expanded=families.payload(support_row) if support_row is not None else None
        out,local,stats=finish(before,raw,t,g['dy_km'],g['dx_km'],guard,expanded)
        box=win['bbox'];bbox=[box[0]+guard,box[1]-guard,box[2]+guard,box[3]-guard];out['native_bbox']=np.array(bbox,np.int32)
        checks.extend([dict(c,check=name+'_'+c['check']) for c in local]);checks.append(dict(check=name+'_finite_starts',passed=bool(np.isfinite(out['z_start']).all())))
        dest=report.with_name(name+'_pre_carry_source.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**out)
        records.append(dict(id=name,bbox=bbox,input_bbox=box,guard_native_cells=guard,**stats,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_PRE_CARRY_SOURCE_CORES_v3.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,
        source_equations_through_stamp_base_rise_complete_for_cores=True,individual_source_carry_applied=False,fresh_plain_calibration_complete=False,
        full_native_windows_complete=False,fresh_stage_c_complete=False,runnable_uplift_field=False,terrain_adopted=False,
        scope='Five 80 by 80 native interiors; input 128 by 128 windows supply certified finite support. No crop-edge reflection is delivered. Source outputs use historical water identities until explicit individual source carry/migration.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,fields=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
