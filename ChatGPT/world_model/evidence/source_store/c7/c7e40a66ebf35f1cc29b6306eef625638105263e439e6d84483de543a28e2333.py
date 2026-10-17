"""Prepare and independently replay region195's original native-grid branch."""
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
TAG='growth_native195_v1'
def prepare(mode):
    from carrand_durable_metadata_v1 import save
    from carrand_controller_identity_v2 import current,held,CHAIN
    from launch_carrand_scoped_worker_v5 import validate_policy
    if mode=='hold':
        import datetime
        s=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=s['pid'],creation_filetime=s['creation_filetime'],requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reason='Build and verify region195 native working inputs, then integrate localized return serially after active erosion.'));print(s);return
    state=held(TAG);r,rr=passed('carrand_growth_working_geometry_v1');whole=read(r['result']['control']['path']);item=next(r for r in whole['regions'] if r['initial_region']==195)
    assert item['branch']=='native';cfg=read(item['profile']['path']);cfg['inputs']['preparation']=item['preparation'];cfg['inputs']['native_geometry']=item['control'];cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json');cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['execution']['prerequisites'].append(dict(stage='measured_native_branch',receipt=rr,control=r['result']['control']))
    stem='carrand_native195_inputs_v1'
    if mode=='verify':
        r,rr=passed(stem);cfg['inputs']['candidate']=r['result']['control'];cfg['execution']['prerequisites'].append(dict(stage='native_inputs',receipt=rr,control=r['result']['control']));stem='carrand_native195_inputs_verified_v1'
    module='build_carrand_native195_inputs_v1';cfg.update(native_stage=mode,worker_module=module,worker_source=ref(T+module+'.py'))
    deps=read(cfg['inputs']['provenance_dependencies']['path']);sources={r['path']:r for r in deps['sources']}
    for n in (module,'carrand_fit_region_native_source_v1','carrand_fit_region_native_source_v2','saral_driver_controls_v1','saral_driver_controls_v2'):sources[T+n+'.py']=ref(T+n+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)];save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json');validate_policy(cfg);save(P+stem+'.json',cfg);print(dict(report=E+stem+'.json',boundary=state['next_task']))

def worker(report,profile):
    import ast,hashlib,io,sys
    import numpy as np
    import saral_driver_controls_v2 as SARAL
    from carrand_bounded_job_v1 import load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    from carrand_fit_region_native_source_v2 import source_fields
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    prep=load_json(bound(cfg['inputs']['preparation']));geo=load_json(bound(cfg['inputs']['native_geometry']))
    assert prep['passed'] and prep['full_driver_prepared'] and geo['passed'] and geo['branch']=='native' and prep['initial_region']==195
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:source={k:f[k] for k in ('zs','km','dmf','u','accf')}
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];outlets=f['driver_outlets'];ulm=f['upl_tr'];inner=f['saral_native_inner_bank'];banktarget=f['saral_native_land_target_m']
    src=source_fields(cfg,prep,('cls','wet','island','carrand_minimum_land_height_m'))
    dry=dict(fixed=src['wet']|src['island']|inner,wet=src['wet']);h,w=own.shape;scale=prep['inherited_upland_scale']
    checks=dict(original_native_branch=geo['model_shape']==list(own.shape) and geo['original_inverse_plan']['axis'] is None and .8<geo['fiso']<1.25,native_floor_support_empty=not bool((own&np.isfinite(src['carrand_minimum_land_height_m'])).any()),source_native_shape=list(own.shape)==prep['native_shape'],no_fixed_owned=not bool((own&dry['fixed']).any()),original_schedule=prep['inherited_tile_steps'] in (300,600) and scale==600/prep['inherited_tile_steps'])
    # Build with explicit inherited arithmetic; verification uses original AST.
    scaled={k:(np.where(ulm,source[k]*scale,source[k]) if scale!=1 else source[k]) for k in ('km','dmf','u')}
    ot=outlets.copy();ot[0,:]=ot[-1,:]=ot[:,0]=ot[:,-1]=True;ot&=~own|np.isin(src['cls'],(0,1,2));ot|=src['wet']&~own
    if not ot.any():ot[0,0]=True
    ot=SARAL.keep_dry_outlets(ot,dry)
    arrays=dict(z_start=source['zs'],packed_owned=np.packbits(own,axis=1,bitorder='little'),packed_outlets=np.packbits(ot,axis=1,bitorder='little'),packed_inner_banks=np.packbits(inner,axis=1,bitorder='little'),K=.00125*scaled['km'].astype(np.float64),D=(.3*scaled['dmf']).astype(np.float64),U=.0006*scaled['u'].astype(np.float64),acc=(1.*source['accf']).astype(np.float64),floor_index=np.array([],np.int64),floor_m=np.array([],np.float64),native_bbox=np.asarray(prep['native_bbox']),native_inner_bank_index=np.flatnonzero(inner),native_inner_bank_target_m=banktarget[inner])
    checks.update(outlets_present=bool(ot.any()),dry_fixed_not_outlets=not bool(ot[dry['fixed']&~dry['wet']].any()),wet_held_outlets=bool((ot[src['wet']]&~own[src['wet']]).all()),inner_bank_start_exact=np.array_equal(source['zs'][inner],banktarget[inner].astype(np.float32)))
    # Reconstruct native geometry; no resampling, axis scaling or return filter.
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'));import cearoi_s12_sheet_geom_v2 as SG
    box=prep['native_bbox'];sg=SG.sheet_geom('lp',7572,8192);geom=sg.geom_grid(np.arange(box[0],box[1],dtype=np.float64),np.arange(box[2],box[3],dtype=np.float64))
    for k,v in geom.items():checks['native_geometry_exact_'+k]=hashlib.sha256(memoryview(np.ascontiguousarray(v)).cast('B')).hexdigest()==geo['geometry'][k]['sha256']
    del geom
    operator={}
    if cfg['native_stage']=='verify':
        candidate=load_json(bound(cfg['inputs']['candidate']));assert candidate['passed'] and candidate['inputs']['preparation']==cfg['inputs']['preparation']
        path=bound(cfg['inputs']['driver']);tree=ast.parse(path.read_text(encoding='utf-8'));tile=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_tile_job')
        scale_node=next(n for n in tile.body if isinstance(n,ast.If) and any(isinstance(x,ast.Name) and x.id=='us_' for x in ast.walk(n.test)))
        start=next(i for i,n in enumerate(tile.body) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='pt' for t in n.targets for x in ast.walk(t)))
        end=next(i for i,n in enumerate(tile.body[start:],start) if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=='len_y' for t in n.targets for x in ast.walk(t)))
        env=dict(np=np,SARAL=SARAL,job=dict(ulm=ulm,trunk=src['wet'],saral_controls=dry),us_=scale,own=own,outl_t=outlets,cls_t=src['cls'],zs_t=source['zs'],km_t=source['km'],dmf_t=source['dmf'],u_t=source['u'],accf_t=source['accf'],kalp=.00125,Dd=.3,u0=.0006,acc_scale=1.)
        exec(compile(ast.Module(body=[scale_node,*tile.body[start:end]],type_ignores=[]),str(path),'exec'),env)
        calls=[n for n in ast.walk(tile) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='_grow' and isinstance(n.args[0],ast.Name) and n.args[0].id=='zs_t'];assert len(calls)==1
        expected={k:eval(compile(ast.Expression(body=calls[0].args[i]),str(path),'eval'),env) for k,i in (('K',4),('D',5),('U',6),('acc',7))}
        with np.load(bound(candidate['payload']),allow_pickle=False) as f:
            for k,v in arrays.items():checks['saved_replay_'+k]=np.array_equal(f[k],v)
            for k,v in expected.items():checks['original_native_argument_'+k]=np.array_equal(f[k],v)
            checks['original_native_outlets']=np.array_equal(np.unpackbits(f['packed_outlets'],axis=1,count=w,bitorder='little').astype(bool),env['ot'])
            checks['original_native_protection']=np.array_equal(np.unpackbits(f['packed_owned'],axis=1,count=w,bitorder='little').astype(bool),~env['pt'])
        payload=candidate['payload'];operator=dict(driver=cfg['inputs']['driver'],native_call_line=calls[0].lineno,return_rule='engine float32 delivery, then fixed-control restoration; no row/column resampling or filter')
    else:
        stream=io.BytesIO();np.savez_compressed(stream,**arrays);checks['output_within_ceiling']=stream.tell()<220*1048576
        if not checks['output_within_ceiling']:raise ValueError('Native input compressed payload exceeds scoped ceiling')
        dest=report.parent/'CARRAND_NATIVE195_INPUTS_v1.npz'
        with dest.open('xb') as f:f.write(stream.getbuffer())
        payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))
    checks={k:bool(v) for k,v in checks.items()};dest=report.parent/('CARRAND_NATIVE195_INPUTS_'+('VERIFIED_' if cfg['native_stage']=='verify' else '')+'v1.json')
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],payload=payload,native_bbox=box,native_shape=[h,w],model_shape=[h,w],model_cells=h*w,model_owned_cells=int(own.sum()),native_floor_cells=0,initial_region=195,branch='native',geometry=geo['geometry'],inherited_tile_steps=prep['inherited_tile_steps'],inherited_upland_scale=scale,operator=operator,native_working_inputs_verified=cfg['native_stage']=='verify' and all(checks.values()),terrain_grown=False,scope='Native195 working inputs retain the original native branch and exact native float32 source. Independent phase replays original scale/outlet AST and all four native growth arguments, plus saved arrays and previously independently proven native metrics. No interpolation, Gaussian return, actual erosion or whole fitting performed.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))

if __name__=='__main__':
    import sys
    prepare(sys.argv[1])
