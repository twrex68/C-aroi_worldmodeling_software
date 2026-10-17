"""Bounded native-grid evolution with original metrics and immutable float64 states."""
import hashlib,importlib.util,json,sys,time
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_growth_bank_checks_v1 import fixed_bank_checks
import saral_driver_growth_state_v4 as STATE

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    control=load_json(bound(cfg['inputs']['native_inputs']))
    assert control['passed'] and control['native_working_inputs_verified'] and control['initial_region']==195 and control['branch']=='native'
    trunk=load_json(bound(cfg['inputs']['native_trunk_proof']));assert trunk['passed']
    with np.load(bound(control['payload']),allow_pickle=False) as f:
        z=f['z_start'];h,w=z.shape
        own=np.unpackbits(f['packed_owned'],axis=1,count=w,bitorder='little').astype(bool)
        outlets=np.unpackbits(f['packed_outlets'],axis=1,count=w,bitorder='little').astype(bool)
        bank=np.unpackbits(f['packed_inner_banks'],axis=1,count=w,bitorder='little').astype(bool)
        params={k:f[k] for k in ('K','D','U','acc')}
        assert len(f['floor_index'])==len(f['floor_m'])==0
        assert np.array_equal(z.ravel()[f['native_inner_bank_index']],f['native_inner_bank_target_m'].astype(np.float32))
    assert z.dtype==np.float32 and list(z.shape)==control['model_shape']==control['native_shape']==[2569,1974]
    assert int(own.sum())==control['model_owned_cells'] and not (bank&(own|outlets)).any()
    floor=np.full(z.shape,-np.inf);yy=np.array([],np.int64);xx=yy.copy();target=np.array([],np.float64)
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SG
    box=control['native_bbox'];sg=SG.sheet_geom('lp',7572,8192)
    geom=sg.geom_grid(np.arange(box[0],box[1],dtype=np.float64),np.arange(box[2],box[3],dtype=np.float64))
    assert set(geom)==set(control['geometry'])
    for k,v in geom.items():
        expected=control['geometry'][k]
        assert v.dtype.str==expected['dtype'] and list(v.shape)==expected['shape'] and hashlib.sha256(memoryview(np.ascontiguousarray(v)).cast('B')).hexdigest()==expected['sha256']
    spec=importlib.util.spec_from_file_location('carrand_native195_engine',bound(cfg['inputs']['engine']));engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    empty_floor=True;delegate_calls=[];legacy_erode=engine.LEGACY.erode
    def delegated_erode(*args,**kwargs):delegate_calls.append(True);return legacy_erode(*args,**kwargs)
    engine.LEGACY.erode=delegated_erode
    region=195;total_steps=control['inherited_tile_steps'];assert total_steps==600
    min_len=min(float(np.hypot(geom['gyy'],geom['gxy']).min()),float(np.hypot(geom['gyx'],geom['gxx']).min()))
    nsub=engine.derive_diff_substeps(float(params['D'].max()),.6,100000.,min_len)
    journal_stem='native_region_195'
    return_native=lambda state,driver,shape:(state.astype(np.float32),dict(branch='native',precision_order=['checkpoint float64','engine delivery float32'],resampling=False,filter=False))
    start_time=time.perf_counter()
    target_step=cfg['target_step'];chunk_steps=cfg['chunk_steps'];assert target_step==chunk_steps and chunk_steps in (25,50)
    reserve=3*(9*z.size+2*1048576);policy=load_json(bound(cfg['execution']['policy']));assert reserve<policy['limits']['output_bytes']
    pre=report.parent/'CARRAND_NATIVE195_GROWTH_PREFLIGHT_v1.json'
    write_new_json(pre,dict(passed=True,model_cells=z.size,owned_cells=int(own.sum()),native_geometry_exact=True,diffusion_substeps=nsub,steps=target_step,checkpoint_reservation_bytes=reserve,no_resampling=True))
    paused=False
    try:
        STATE.grow(engine,z,geom,(~own).astype(np.uint8),outlets,params['K'],params['D'],params['U'],params['acc'],own,report.parent/(journal_stem+'.npz'),
            cfg['algorithm_signature'],total_steps,100000.,True,chunk_steps=chunk_steps,pause_after_steps=target_step,checkpoint_max_blob_bytes=126*1048576,bed_floor=floor)
    except SystemExit as e:
        if e.code!=86:raise
        paused=True
    journal=report.parent/(journal_stem+'.journal');cp=journal/'commit-000001.json';commit=load_json(cp);blob=journal/commit['blob']['path']
    with np.load(blob,allow_pickle=False) as f:state=f['z64'];done=int(f['done']);hist=f['hist'];records=json.loads(str(f['records']));stopped=int(f['stopped'])
    checks=dict(expected_complete_chunk=done==target_step and stopped==-1 and paused,float64_state=state.dtype==np.float64 and state.shape==z.shape,
        finite_state=bool(np.isfinite(state).all()),held_cells_exact=np.array_equal(state[~own],z[~own]),complete_history=len(hist)==len(records)==done,
        all_steps_present=[r['step'] for r in records]==list(range(1,done+1)),sediment_ledgers_balanced=all(abs(r['balance_err'])<=.01 for r in records),
        original_empty_floor_delegate=delegate_calls==[True],native_geometry_exact=True,no_native_floor_constraints=control['native_floor_cells']==0)
    checks.update(fixed_bank_checks(state,z,own,outlets,bank));delivered,operator=return_native(state,None,z.shape)
    checks['native_engine_delivery_exact']=np.array_equal(delivered,state.astype(np.float32))
    dest=report.parent/'CARRAND_NATIVE195_GROWTH_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],preflight=ref(pre),initial_region=195,model_cells=z.size,model_shape=list(z.shape),native_bbox=box,
        completed_steps=done,inherited_total_steps=total_steps,chunk_steps=chunk_steps,remaining_steps=total_steps-done,checkpoint=ref(blob),commit=ref(cp),algorithm_signature=cfg['algorithm_signature'],journal_signature=commit['signature'],
        return_operator=operator,native_floor_cells=0,fixed_bank_cells=int(bank.sum()),active_floor_path=False,step_and_checkpoint_seconds=time.perf_counter()-start_time,
        full_growth_step_verified=all(checks.values()),raw_growth_complete=False,full_terrain_grown=False,hydrology_computed=False,
        scope='Actual original native-grid bounded prefix; no axis resampling or Gaussian return. Empty floor delegates to original engine. Float64 checkpoint and all numerical ledgers retained. Recovery, continued schedule, native restoration, whole fitting and hydrology remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
