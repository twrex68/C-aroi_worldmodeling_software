"""Exercise actual driver tile functions on current source and all resample paths."""
import ast,json,os,sys,time
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,PKG,load_json,write_new_json,file_identity,run
from adopt_saral_feature_cuts_v2 import read,arrays
import saral_driver_controls_v1 as SARAL
PROFILE=PKG/'profiles/saral_driver_controls_v1.json'

def driver(path,engine):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    names={'_grow','_tile_job','_savez_atomic','_iso33_plan'}
    nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==names
    ns=dict(np=np,ndimage=ndimage,time=time,os=os,json=json,Path=Path,E5=engine,SARAL=SARAL,ISO_MIN=1.25,ISO_INV=.8,ISO33_CHUNK_PX=4000000,CHUNK_STEPS=50,CHUNK_MIN_CELLS=1500000,_ROUTING38='d8')
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
    return ns

class SyntheticGeometry:
    kind='affine'
    def __init__(self,engine,dy,dx):self.engine=engine;self.dy=dy;self.dx=dx
    def geom_grid(self,ys,xs):return self.engine.geom_from_affine(np.eye(2),self.dy,self.dx,np.zeros((len(ys),len(xs))))

def job(a,sg,bbox,work,control,steps):
    h,w=a['z_start'].shape
    own=~a['protect'].astype(bool)&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
    own[0,:]=own[-1,:]=own[:,0]=own[:,-1]=False
    if isinstance(sg,SyntheticGeometry):lat=(0.,0.,0.);J=np.eye(2);dl=(sg.dy,sg.dx)
    else:lat=(sg.c0,sg.cy,sg.cx);J=sg.J;dl=(sg.dlat_km,sg.dlon_km)
    work.mkdir()
    return dict(ti=0,bbox=(0,h,0,w),origin=(bbox[0],bbox[2]),lat_affine=lat,J=J,dl=dl,sg=sg,zs=a['z_start'].astype(np.float32),km=a['k_mult'],dmf=a['d_mult'],u=a['u_shape'],accf=a['acc_crit_km2'],own=own,outl=a['outlets'].astype(bool),cls=a['cls'],kalp=.00125,D=.3,u0=.0006,acc_scale=1.,dt=100000.,max_steps=steps,iso_mode='fine',sig='bounded-saral-controls-v1',routing='d8',no_stop=True,work=str(work),n_groups=1,saral_controls=control)

def execute(d,j):
    m=d['_tile_job'](j)
    with np.load(Path(j['work'])/'tile_0000.npz') as f:z=f['z']
    return z,m

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_erosion_v7 as E5
    import cearoi_s12_sheet_geom_v2 as SGEO
    old=driver(ROOT/p['inputs']['legacy_driver']['path'],E5);new=driver(ROOT/p['inputs']['candidate_driver']['path'],E5)
    ctl=read(p['inputs']['source']);a=arrays(ctl['payload']);c=SARAL.from_fields(a,np.s_[:,:]);b=ctl['native_bbox']
    checks={};rows=[]
    j=job(a,SGEO.sheet_geom('lp',7572,8192),b,report.parent/'native',c,6)
    z,m=execute(new,j);fixed=c['fixed'];prep=SARAL.prepare_job(j)
    checks['native_all_807_fixed_exact']=int(fixed.sum())==807 and np.array_equal(z[fixed],c['target'][fixed])
    checks['native_wet_not_eroded']=not np.any(prep['own']&c['wet']) and np.all(prep['outl'][c['wet']])
    checks['native_registered_bbox']=m['bbox']==b
    checks['native_actual_six_steps']=m['steps']==6
    checks['native_unheld_terrain_evolved']=bool(np.any(z[prep['own']]!=j['zs'][prep['own']]))
    checks['native_signature_contains_controls']='|saral45:' in m['sig']
    try:SARAL.check_full_sheet(a,a['z_start'].shape)
    except ValueError:checks['crop_refused_by_full_sheet_entry']=True
    else:checks['crop_refused_by_full_sheet_entry']=False
    floor=a['carrand_minimum_land_height_m'];dryfloor=np.isfinite(floor)&~c['wet'];viol=dryfloor&(z.astype(float)<floor-0.0002)
    out=report.parent/'SARAL_DRIVER_HOLD_CORE_v1.npz'
    with out.open('xb') as f:np.savez_compressed(f,z=z,native_bbox=np.array(b),fixed=fixed,wet=c['wet'],own=prep['own'],floor_violation=viol)
    rows.append(dict(case='current_native_core',metadata=m,fixed_cells=int(fixed.sum()),floor_violations=int(viol.sum()),maximum_floor_shortfall_m=float(np.max(np.where(viol,floor-z,0),initial=0))))
    # Small asymmetric controls force every actual v44/v45 resampling branch.
    h,w=24,26;yy,xx=np.mgrid[:h,:w];start=(200+3*yy+5*np.abs(xx-13)+.1*yy*xx).astype(np.float32)
    sa=dict(z_start=start,u_shape=np.ones((h,w)),k_mult=np.ones((h,w)),d_mult=np.ones((h,w)),acc_crit_km2=np.ones((h,w))*8,protect=np.zeros((h,w),bool),outlets=np.zeros((h,w),bool),cls=np.full((h,w),11),lem_extra=np.zeros((h,w),bool))
    fx=np.zeros((h,w),bool);fx[4:20,11]=True;fx[7:10,5:9]=True;wet=np.zeros_like(fx);wet[4:20,11]=True;sc=dict(fixed=fx,wet=wet,target=start)
    for name,dy,dx,mode in [('native',1,1,'fine'),('rows_up',2,1,'fine'),('cols_down',2,1,'coarse'),('cols_up',1,2,'fine'),('rows_down',1,2,'coarse')]:
        sg=SyntheticGeometry(E5,dy,dx)
        j0=job(sa,sg,[0,h,0,w],report.parent/(name+'_old'),None,2);j0['iso_mode']=mode
        plan=old['_iso33_plan'](j0['bbox'],j0['origin'],j0['lat_affine'],j0['J'],j0['dl'],mode)
        j0['iso33']=plan if plan['axis'] else None
        z0,m0=execute(old,j0)
        j1=dict(j0,work=str(report.parent/(name+'_null')));Path(j1['work']).mkdir();z1,m1=execute(new,j1)
        checks[name+'_null_bit_exact']=np.array_equal(z0,z1)
        j2=dict(j0,saral_controls=sc,work=str(report.parent/(name+'_held')));Path(j2['work']).mkdir();z2,m2=execute(new,j2)
        checks[name+'_fixed_exact']=np.array_equal(z2[fx],start[fx])
        checks[name+'_movable_evolves']=bool(np.any(z2[SARAL.prepare_job(j2)['own']]!=start[SARAL.prepare_job(j2)['own']]))
        rows.append(dict(case=name,plan=plan,metadata=m2,legacy_fixed_drift_m=float(np.max(np.abs(z0[fx]-start[fx])))))
    checks={k:bool(v) for k,v in checks.items()}
    rec=dict(passed=all(checks.values()),checks=checks,cases=rows,payload=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),scope='Actual _tile_job and _grow functions, with native registered source and every resampling branch. Six-step native pilot, not production erosion/fits/terrain. Floor violations are measured separately; v45 preserves current held banks/water only.')
    write_new_json(report.parent/'SARAL_DRIVER_CONTROLS_v1.json',rec);write_new_json(report,rec)

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('saral_driver_controls_v1.py'),)))
