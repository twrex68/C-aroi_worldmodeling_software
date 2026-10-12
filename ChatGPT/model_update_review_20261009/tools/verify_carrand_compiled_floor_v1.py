"""Kernel conservation, original-engine null path and active-floor continuation."""
import importlib.util
import sys
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
import carrand_erosion_floor_v1 as OLD
import carrand_erosion_floor_v2 as NEW
import saral_driver_growth_state_v4 as STATE


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    enginepath=bound(cfg['inputs']['engine']);spec=importlib.util.spec_from_file_location('carrand_floor_engine_proof',enginepath);engine=importlib.util.module_from_spec(spec);spec.loader.exec_module(engine)
    rng=np.random.default_rng(72391);H,W=19,27;N=H*W;y,x=np.mgrid[:H,:W];start=(500-7*y+np.sin(x*.7)*4).astype(np.float64)
    p=np.zeros((H,W),bool);p[[0,-1]]=True;p[:,[0,-1]]=True;p[5:8,4]=True
    low=start-.02;low[::3]=-np.inf
    gy=np.full(N,.7);gx=np.full(N,1.3);zero=np.zeros(N);area=np.full(N,.91);d=rng.uniform(.15,.6,N)
    z1=start.copy();z2=start.copy();m1=OLD.diffuse(z1,p,gy,zero,zero,gx,area,d,.6,1e5,3,low);m2=NEW.diffuse(z2,p,gy,zero,zero,gx,area,d,.6,1e5,3,low)
    checks=dict(diffusion_matches_numpy_oracle=bool(np.max(np.abs(z1-z2))<1e-10),diffusion_respects_floors=bool(np.all(z2>=low-1e-10)),
        diffusion_protected_exact=np.array_equal(z2[p],start[p]),diffusion_limiting_exercised=m2['diffusion_limited_faces']>0,
        diffusion_conserves_volume=abs(float(np.sum((z2-start)*area.reshape(H,W))))<1e-9)
    recv=np.arange(N,dtype=np.int32)+1;recv[-1]=-1;order=np.arange(N-1,-1,-1,dtype=np.int32);zz=np.arange(N,0,-1,dtype=np.float64);acc=np.full(N,100.);dist=np.full(N,1000.);k=np.full(N,.001);crit=np.zeros(N);flo=zz-.01;prot=np.zeros(N,bool)
    a=zz.copy();b=zz.copy();i1=OLD.incise(order,recv,a,acc,dist,prot,k,.5,1e5,crit,flo,area);i2=NEW.incise(order,recv,b,acc,dist,prot,k,.5,1e5,crit,flo,area)
    checks.update(incision_exact=np.array_equal(a,b),incision_report_exact=i1==i2,incision_limiting_exercised=i2['incision_limited_cells']>0,incision_respects_floors=bool((b>=flo).all()))
    geom=dict(gyy=gy.reshape(H,W).astype(np.float32),gxy=zero.reshape(H,W).astype(np.float32),gyx=zero.reshape(H,W).astype(np.float32),gxx=gx.reshape(H,W).astype(np.float32),area_km2=area.reshape(H,W));out=p.copy()
    kwargs=dict(geom=geom,protect=p,outlets=out,params=dict(K=.001,D=.3,n_steps=2,dt=1e5,denude_sigma_px=0.),fill_mode='drain',uplift=np.zeros((H,W)),acc_crit_km2=np.zeros((H,W)),track_mask=~p)
    old,rep=engine.LEGACY.erode(start,**kwargs);null,repn=engine.erode(start,**kwargs)
    checks['no_floor_path_bit_exact']=np.array_equal(old,null)
    # The unchanged v8 loop with its NumPy kernels is the active-floor oracle.
    spec=importlib.util.spec_from_file_location('carrand_floor_engine_oracle',bound(cfg['inputs']['oracle_engine']));oracle=importlib.util.module_from_spec(spec);spec.loader.exec_module(oracle)
    active,active_rep=engine.erode(start,bed_floor=low,**kwargs);expected,oldrep=oracle.erode(start,bed_floor=low,**kwargs)
    checks['active_engine_matches_oracle_float32']=np.array_equal(active,expected)
    common=dict(engine=engine,z_in=start,geom=geom,prot=p,outl=out,K=np.full((H,W),.001),D=np.full((H,W),.3),U=np.zeros((H,W)),acc=np.zeros((H,W)),track=~p,
        sig='compiled-floor-v1-'+cfg['inputs']['engine']['sha256']+cfg['inputs']['provenance_dependencies']['sha256'],max_steps=2,dt=1e5,no_stop=True,chunk_steps=1,checkpoint_max_blob_bytes=126*1048576,bed_floor=low)
    reference,fullrep=STATE.grow(path=report.parent/'reference.npz',**common)
    interrupted=False
    try:STATE.grow(path=report.parent/'continuation.npz',pause_after_steps=1,**common)
    except SystemExit as err:interrupted=err.code==86
    resumed,resrep=STATE.grow(path=report.parent/'continuation.npz',**common)
    checks.update(compiled_kernels_used=bool(NEW._incise.signatures and NEW._diffuse.signatures),intentional_interruption_recorded=interrupted,
        active_floor_checkpoint_continuation_exact=np.array_equal(reference,resumed),continuation_reports_resumed=resrep['exact_state']['resumed'])
    dest=report.parent/'CARRAND_COMPILED_FLOOR_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        diffusion_maximum_oracle_error_m=float(np.max(np.abs(z1-z2))),diffusion_report=m2,incision_report=i2,checkpoint_reference=fullrep['exact_state'],checkpoint_continuation=resrep['exact_state'],
        full_growth_step_verified=False,exact_recovery_verified=False,scope='Compiled optional-floor numerical witness; no-floor engine path exactly inherited, active-floor result matches v8 oracle. Immutable continuation exact inside one bounded process. Fresh-process active-floor recovery and full-grid runtime remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
