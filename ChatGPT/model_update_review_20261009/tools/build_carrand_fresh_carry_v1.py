"""Carry approved individual shore controls into certified fresh native cores.

The coarse regional datum uses the recalibrated outer apron heights. A finite
residual extension joins exact controls to this support; it does not change an
approved control, turn upland features into plains, or create channel beds.
"""
from pathlib import Path
import io
import hashlib
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
import carrand_source_support_v2 as carry
import prove_carrand_source_carry_v3 as prior
import build_carrand_families_v1 as families
from world_model.checkpoint import CheckpointStore
from world_model.completion import canonical_bytes

PROFILE = PKG/'profiles/carrand_fresh_carry_v1.json'


def bound(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def sample(a, bbox, origin, step):
    y0,y1,x0,x1 = bbox
    yy,xx = np.meshgrid((np.arange(y0,y1)-origin[0])/step,
                        (np.arange(x0,x1)-origin[1])/step, indexing='ij')
    return ndi.map_coordinates(a,[yy,xx],order=1,mode='nearest')


def extended_target(coarse, idx, values, width, shape, box, origin, q, radius):
    """Exact native controls plus a C1 taper of their nearest residual.

    Distances >= radius have zero correction, so radius+1 native halo fully
    determines every returned value, including when the halo has no controls.
    """
    y0,y1,x0,x1 = box; oy,ox = origin; h,w = shape
    a=max(y0-oy-radius-1,0); b=min(y1-oy+radius+1,h)
    c=max(x0-ox-radius-1,0); d=min(x1-ox+radius+1,w)
    target=sample(coarse,[a+oy,b+oy,c+ox,d+ox],origin,q).astype(float)
    selected=(idx//width>=a)&(idx//width<b)&(idx%width>=c)&(idx%width<d)
    yi=idx[selected]//width-a; xi=idx[selected]%width-c
    controls=np.zeros(target.shape,bool);controls[yi,xi]=True
    if controls.any():
        delta=np.zeros(target.shape,float);delta[yi,xi]=values[selected]-target[yi,xi]
        distance, nearest=ndi.distance_transform_edt(~controls,return_indices=True)
        t=np.clip(1-distance/radius,0,1);t=t*t*(3-2*t)
        target += t*delta[tuple(nearest)]
        target[yi,xi]=values[selected]
    return target[y0-oy-a:y1-oy-a,x0-ox-c:x1-ox-c].astype(np.float32)


def raise_blend(raised,box,origin,radius):
    y0,y1,x0,x1=box;oy,ox=origin;h,w=raised.shape
    a=max(y0-oy-radius-1,0);b=min(y1-oy+radius+1,h)
    c=max(x0-ox-radius-1,0);d=min(x1-ox+radius+1,w)
    patch=raised[a:b,c:d]
    if not patch.any():return np.zeros((y1-y0,x1-x0),np.float32)
    if patch.all():return np.ones((y1-y0,x1-x0),np.float32)
    dist=ndi.distance_transform_edt(~patch)[y0-oy-a:y1-oy-a,x0-ox-c:x1-ox-c]
    t=np.clip(1-dist/radius,0,1)
    return (t*t*(3-2*t)).astype(np.float32)


def worker(report):
    cfg=load_json(PROFILE); inputs=cfg['inputs']; paths={k:ROOT/v['path'] for k,v in inputs.items()}
    for k,path in paths.items():
        if file_identity(path)['sha256']!=inputs[k]['sha256']:raise ValueError('Changed '+k)
    approval=load_json(paths['approval']); control=load_json(paths['control']); calibration=load_json(paths['calibration'])
    if not approval['approved'] or approval['calibration']['sha256']!=inputs['calibration']['sha256']:raise ValueError('Approval binding')
    if not all(load_json(paths[k])['passed'] for k in ('source_verified','calibration_verified')):raise ValueError('Unverified source')
    source=load_json(paths['source']); own=load_json(paths['ownership']); candidates=load_json(paths['candidates'])
    calibrated=families.payload(calibration)
    idx=calibrated['native_plain_index']; codes=calibrated['native_plain_lake_code']; values=calibrated['native_plain_datum_m']
    with np.load(paths['scaffold'],allow_pickle=False) as a:
        shores=a['native_shore_index']; minimum=a['native_shore_minimum_m']; old_coarse=a['coarse_plain_datum_m']
    with np.load(paths['crop'],allow_pickle=False) as a:cls=a['cls'];land=a['land_final']
    with np.load(paths['mask'],allow_pickle=False) as a:water=a['water_feature_id']
    h,w=cls.shape; origin=(1120,2100); q=control['parameters']['coarse_step_native_cells']
    with np.load(ROOT/own['payload']['path'],allow_pickle=False) as a:passive=a['class12_plain_candidate']
    if file_identity(ROOT/own['payload']['path'])['sha256']!=own['payload']['sha256']:raise ValueError('Ownership payload')
    dry=(land==1)&~np.isin(cls,(0,1,2,3))&(water==0);del land
    with np.load(paths['outlet_patch'],allow_pickle=False) as a:dry[60:1040,1300:2580]&=~a['remove_artificial_barrier']
    passive &= dry
    reference=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    valid=passive[::q,::q].astype(float); weight=ndi.gaussian_filter(valid,3,mode='nearest')
    base=ndi.gaussian_filter(reference[1120:3424:q,2100:4860:q].astype(float)*valid,3,mode='nearest')/np.maximum(weight,1e-9)
    nearest=ndi.distance_transform_edt(weight<=.01,return_distances=False,return_indices=True)
    base=base[tuple(nearest)].astype(np.float32);del nearest,reference,passive,valid,weight
    coarse_codes=np.zeros(old_coarse.shape,np.uint8); levels=[0.];old_levels=[0.]
    for code,(rec,cal) in enumerate(zip(control['lakes'],calibration['lakes']),1):
        if rec['id']!=cal['lake']:raise ValueError('Lake order')
        for start in range(0,h,128):
            yy,xx=np.nonzero(water[start:start+128]==code)
            coarse_codes[(yy+start)//q,xx//q]=code
        active=idx[codes==code];coarse_codes[(active//w)//q,(active%w)//q]=code
        old_levels.append(rec['outer_regional_plain_datum_m'])
        levels.append(rec['outer_regional_plain_datum_m']+(cal['rise_scale']-1)*rec['shape_amplitude_m'])
    nearest=ndi.distance_transform_edt(coarse_codes==0,return_distances=False,return_indices=True)
    nearest_codes=coarse_codes[tuple(nearest)]
    sigma=control['parameters']['coarse_smoothing_sigma_cells']
    old_rebuilt=ndi.gaussian_filter(np.array(old_levels)[nearest_codes],sigma,mode='nearest').astype(np.float32)
    if not np.array_equal(old_rebuilt,old_coarse):raise ValueError('Original coarse support does not replay')
    coarse=ndi.gaussian_filter(np.array(levels)[nearest_codes],sigma,mode='nearest').astype(np.float32)
    del nearest,nearest_codes,old_rebuilt
    raised=np.zeros((h,w),bool)
    a=np.load(paths['raise_mask'],mmap_mode='r',allow_pickle=False);raised[30:,:]=a[:,12:2772];del a
    signature=hashlib.sha256(canonical_bytes(dict(inputs=inputs,parameters=cfg['parameters']))).hexdigest()
    journal=CheckpointStore(report.parent/'checkpoints',signature,max_blob_bytes=1024*1024,max_entries=8)
    paths_by_source={r['original']['path'].rsplit('/',1)[-1]:ROOT/r['candidate']['path'] for r in candidates['producers']}
    for r in candidates['producers']:
        if file_identity(ROOT/r['candidate']['path'])['sha256']!=r['candidate']['sha256']:raise ValueError('Candidate changed')
    checks=[];rows=[]
    for win in source['windows']:
        original=families.payload(win);box=win['bbox'];ya,yb,xa,xb=box
        sl=(slice(ya-origin[0],yb-origin[0]),slice(xa-origin[1],xb-origin[1]));shape=original['cls'].shape
        target=extended_target(coarse,idx,values,w,(h,w),box,origin,q,cfg['parameters']['control_residual_radius_native_cells'])
        blend=raise_blend(raised,box,origin,cfg['parameters']['outside_raise_native_cells'])
        wet=water[sl].copy(); surface=np.zeros(shape,np.float32)
        for rec in control['lakes']:surface[wet==rec['code']]=rec['lake_surface_m']
        floor=np.full(shape,-np.inf,np.float32)
        near=(shores//w>=ya-origin[0])&(shores//w<yb-origin[0])&(shores%w>=xa-origin[1])&(shores%w<xb-origin[1])
        floor[shores[near]//w-(ya-origin[0]),shores[near]%w-(xa-origin[1])]=minimum[near]
        pack=dict(target_base_m=target,baseline_base_m=sample(base,box,origin,q),eligible_land=dry[sl]&(blend>0),
                  selected_water=np.isin(wet,(1,2,3,4)),water_surface_m=surface,blend_weight=blend,minimum_land_height_m=floor)
        packfile=report.with_name(win['id']+'_support.npz')
        with packfile.open('xb') as f:np.savez_compressed(f,**pack)
        manifest=report.with_name(win['id']+'_support.json')
        write_new_json(manifest,dict(schema='carrand-source-window-pack-v1',shape=list(shape),origin_yx=[ya,xa],payload=dict(path=packfile.name,**file_identity(packfile)),
            binding=dict(source=win['payload'],calibration=inputs['calibration'],approval=inputs['approval'],parameters=cfg['parameters'])))
        pack=carry.load_pack(manifest,shape,(ya,xa))
        excluded={'cls','legacy_lake_id','reference_m','native_bbox','stamp_base_nominal_rise_m','stamp_base_applied_rise_m'}
        fields={k:v for k,v in original.items() if k not in excluded}
        namespace=dict(CARRAND=carry,carrand_fields=fields,z_rec=original['reference_m'],cls=original['cls'],carrand_support=pack)
        prior.statement(paths_by_source['l3_uplift_field_v25.py'],'CARRAND.rebase_stage_c',namespace)
        out=namespace['carrand_fields']
        # Explicit downstream state: floors and IDs must survive serialization.
        out['carrand_minimum_land_height_m']=floor.copy();out['carrand_water_feature_id']=wet
        payload=report.with_name(win['id']+'_carried_source.npz')
        with payload.open('xb') as f:np.savez_compressed(f,**out)
        entry=journal.commit(payload.read_bytes(),dict(window=win['id'],native_bbox=box,next_window=len(rows)+1,algorithm='fresh-source-boundary-carry',rng_state=None))
        active=out['carrand_support_active']; relative=('u_shape','k_mult','d_mult','acc_crit_km2','upl_type','upl_group','canyon_h','protect','outlets','lem_extra')
        checks.extend([dict(check=win['id']+'_relative_fields_exact',passed=all(np.array_equal(out[k],fields[k]) for k in relative)),
                       dict(check=win['id']+'_outside_unchanged',passed=all(np.array_equal(out[k][~active],v[~active],equal_nan=True) for k,v in fields.items())),
                       dict(check=win['id']+'_wet_level',passed=np.array_equal(out['z_start'][pack['selected_water']],surface[pack['selected_water']])),
                       dict(check=win['id']+'_dry_floor',passed=bool(np.all(out['z_start'][np.isfinite(floor)]>=floor[np.isfinite(floor)]-.002)))])
        rows.append(dict(id=win['id'],bbox=box,source_payload=win['payload'],payload=bound(payload),support_manifest=bound(manifest),checkpoint=entry['sequence'],summary=namespace['carrand_report']))
    regional=report.with_name('CARRAND_FRESH_REGIONAL_SUPPORT_v1.npz')
    with regional.open('xb') as f:np.savez_compressed(f,coarse_plain_datum_m=coarse,coarse_reference_base_m=base,coarse_lake_code=coarse_codes,outer_levels_m=np.array(levels),native_origin_yx=np.array(origin),native_shape=np.array((h,w)))
    for k,path in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(path)['sha256']==inputs[k]['sha256']))
    dest=report.with_name('CARRAND_FRESH_SOURCE_CARRY_v1.json')
    write_new_json(dest,dict(schema='carrand-fresh-source-carry-v1',inputs=inputs,parameters=cfg['parameters'],checks=checks,windows=rows,regional_support=bound(regional),
        checkpoint_signature=signature,calibrations=calibration['lakes'],source_boundary_proof_passed=all(c['passed'] for c in checks),
        scope='Five certified 80x80 fresh C26 cores with approved source carry and serialized dry-shore floors/individual IDs. Regional support is a control lattice, not finished terrain.',
        full_stages_run=False,terrain_ready=False,terrain_adopted=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,control=bound(dest)))


if __name__=='__main__':
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(carry.__file__),Path(prior.__file__),Path(families.__file__))))
