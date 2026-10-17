"""One real complete-region fine-grid step, with immutable float64 checkpoint."""
import hashlib
import json
import importlib.util
import sys
import time
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
import saral_driver_growth_state_v4 as STATE
from carrand_local_native_return_v1 import local_return
from carrand_growth_bank_checks_v1 import load_bank_mask,fixed_bank_checks


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    control=load_json(bound(cfg['inputs']['fine_grid']));assert control['passed'] and control['full_resampling_verified']
    fine=load_json(bound(cfg['inputs']['fine_start']));geo=load_json(bound(cfg['inputs']['native_geometry']))
    box=control['native_bbox'];assert box==fine['native_bbox']==geo['bbox']
    assert fine['passed'] and geo['passed']
    with np.load(bound(control['start_payload']),allow_pickle=False) as p:
        z=p['z_start'];own=np.unpackbits(p['packed_owned'],axis=1,count=control['model_shape'][1],bitorder='little').astype(bool);outlets=np.unpackbits(p['packed_outlets'],axis=1,count=control['model_shape'][1],bitorder='little').astype(bool)
        floor=np.full(z.shape,-np.inf);floor.ravel()[p['floor_index']]=p['floor_m'];q0=p['q0'];q1=p['q1'];vq=p['vq'];yy=p['native_floor_y'];xx=p['native_floor_x'];target=p['native_floor_m']
    with np.load(bound(control['start_payload']),allow_pickle=False) as p:
        repair_y=p['repair_native_y'];repair_x=p['repair_native_x'];repair_start=p['repair_native_start_m']
    return_native=lambda state,driver,shape:local_return(state,z,driver,shape,repair_y,repair_x,repair_start)
    bank=load_bank_mask(control)
    assert not (bank&(own|outlets)).any()
    params={}
    for key,r in control['parameters'].items():
        with np.load(bound(r['payload']),allow_pickle=False) as p:params[key]=p[key]
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v4 as E
    H,W=z.shape;fy=fine['fy'];c0,cy,cx=geo['lat_affine'];J=np.array(geo['jacobian']);geom={k:np.empty(z.shape,np.dtype(v['dtype'])) for k,v in control['geometry'].items()}
    for y0 in range(0,H,128):
        y1=min(y0+128,H);yc=(np.arange(y0,y1)+.5)/fy-.5;lat=c0+np.add.outer(cy*(yc+box[0]),cx*np.arange(box[2],box[3],dtype=np.float64))
        g=E.geom_from_affine(J,geo['ns_km'],geo['ew_km_equator'],lat)
        for k in geom:geom[k][y0:y1]=g[k]/fy if k in ('gyy','gxy','area_km2') else g[k]
    del lat,g
    assert all(hashlib.sha256(memoryview(v).cast('B')).hexdigest()==control['geometry'][k]['sha256'] for k,v in geom.items())
    spec=importlib.util.spec_from_file_location('carrand_fit_region_floor_engine',bound(cfg['inputs']['engine']));engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    sigma=.5*fy;min_len=min(float(np.hypot(geom['gyy'],geom['gxy']).min()),float(np.hypot(geom['gyx'],geom['gxx']).min()));nsub=engine.derive_diff_substeps(float(params['D'].max()),.6,100000.,min_len)
    region=int(control['initial_region']);total_steps=int(control['inherited_tile_steps']);assert total_steps in (300,600)
    empty_floor=not bool(np.isfinite(floor).any());delegate_calls=[]
    if empty_floor:
        legacy_erode=engine.LEGACY.erode
        def delegated_erode(*args,**kwargs):
            delegate_calls.append(True);return legacy_erode(*args,**kwargs)
        engine.LEGACY.erode=delegated_erode
    journal_stem='fit_region_%03d'%region
    start_time=time.perf_counter()
    pre=report.parent/'CARRAND_FIT_REGION_GROWTH_PREFLIGHT_v1.json'
    write_new_json(pre,dict(passed=True,inputs=cfg['inputs'],model_shape=list(z.shape),model_cells=z.size,owned_cells=int(own.sum()),floor_cells=int(np.isfinite(floor).sum()),diffusion_substeps=nsub,
        minimum_step_km=min_len,maximum_D=float(params['D'].max()),native_floor_cells=len(target),planned_step=1,inherited_total_steps=total_steps,no_stop=True,
        scope='All saved full-grid inputs and registered geometry loaded and checked before real erosion; not a completed step.'))
    paused=False
    try:
        STATE.grow(engine,z,geom,(~own).astype(np.uint8),outlets,params['K'],params['D'],params['U'],params['acc'],own,report.parent/(journal_stem+'.npz'),
            cfg['algorithm_signature'],total_steps,100000.,True,chunk_steps=1,pause_after_steps=1,checkpoint_max_blob_bytes=126*1048576,bed_floor=floor)
    except SystemExit as e:
        if e.code!=86:raise
        paused=True
    journal=report.parent/(journal_stem+'.journal');commit=load_json(journal/'commit-000001.json');blob=journal/commit['blob']['path']
    with np.load(blob,allow_pickle=False) as p:current=p['z64'];hist=p['hist'];done=int(p['done']);records=str(p['records']);pits=p['initial_pits']
    checks=dict(intentional_boundary_stop=paused,one_full_group_step=done==1 and list(current.shape)==control['model_shape'],exact_float64_checkpoint=current.dtype==np.float64,
        finite_state=bool(np.isfinite(current).all()),held_model_cells_bit_exact=np.array_equal(current[~own],z[~own]),
        floor_enforced_inside_engine=bool(np.all(current>=floor-1e-8)),history_complete=len(hist)==1,
        checkpoint_within_blob_limit=blob.stat().st_size<=126*1048576)
    checks.update(fixed_bank_checks(current,z,own,outlets,bank))
    returned,operator=return_native(current,cfg['inputs']['driver'],tuple(control['native_shape']))
    back=returned[yy,xx];del returned
    ledger=json.loads(records)[-1]
    tolerance=max(1e-6,1e-12*float(np.sum(np.abs(current)*geom['area_km2'])))
    checks['sediment_ledger_balanced']=abs(ledger['balance_err'])<=.01
    if not empty_floor:checks['diffusion_conservation_within_roundoff']=abs(ledger['diffusion_volume_residual_m_km2'])<=tolerance
    checks['original_no_floor_delegate_used_when_applicable']=not empty_floor or delegate_calls==[True]
    checks['every_native_shore_floor_survives_real_step']=bool((back>=target).all())
    doc=report.parent/'CARRAND_FIT_REGION_GROWTH_STEP_v4.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],preflight=dict(path=pre.relative_to(ROOT).as_posix(),**file_identity(pre)),
        localized_return_repair_cells=len(repair_y),fixed_bank_cells=int(bank.sum()),model_cells=current.size,model_shape=list(current.shape),native_bbox=box,initial_region=region,return_operator=operator,diffusion_residual_tolerance_m_km2=None if empty_floor else tolerance,latest_ledger=ledger,completed_steps=done,inherited_total_steps=total_steps,remaining_steps=total_steps-done,
        checkpoint=dict(path=blob.relative_to(ROOT).as_posix(),**file_identity(blob)),commit=dict(path=(journal/'commit-000001.json').relative_to(ROOT).as_posix(),**file_identity(journal/'commit-000001.json')),
        algorithm_signature=cfg['algorithm_signature'],journal_signature=commit['signature'],native_floor_margin_min_m=float(np.min(back-target)) if len(target) else None,initial_pits=int(pits.sum()),records=records,
        native_floor_cells=len(target),active_floor_path=not empty_floor,original_no_floor_delegate_calls=len(delegate_calls),diffusion_ledger_reported=not empty_floor,
        step_and_checkpoint_seconds=time.perf_counter()-start_time,full_growth_step_verified=all(checks.values()),full_terrain_grown=False,exact_full_state_recovery_verified=False,
        scope='Actual complete fit-dependency region advanced one original fine-grid erosion step on its verified inherited schedule. Empty floor support delegates to the original v7 engine; its absent diffusion-volume diagnostic is not claimed measured. Active floor support retains conservative internal bounds. Exact float64 state is retained; recovery, remaining growth and later terrain stages remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
