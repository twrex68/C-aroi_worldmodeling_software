"""Qualify short retained cache and bind the single diagnosed startup retry.
Reuse unchanged F93/chain57/E7; no terrain or source correction. Previous long
Windows cache-path failure and all usage remain. Small numerical fixture only.
"""
import os,json,hashlib,contextlib,ast
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';here=root/'v3_new_world/modeling/scripts'
out=rf/'hp_preflight2';work=rf/'_w_hpr2';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import s13_complete_v10 as C
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,v):
 p=out/name
 with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2);f.flush();os.fsync(f.fileno())
 return dict(path=str(p),sha256=sha(p))
with (work/'preflight.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  # Confirm the prior failure precedes the first incision in E7.
  failed=rf/'lp_rolling_gis_25m_20261103_physical1';fail=read(failed/'FAILURE.json');assert not fail['saved_checkpoints'];assert 'FileNotFoundError' in fail['error']
  y,x=np.mgrid[:9,:9];z=400.-.5*y-.3*x+.02*np.sin(x);prot=np.zeros(z.shape,bool);prot[[0,-1]]=True;prot[:,[0,-1]]=True;outlets=np.zeros(z.shape,bool);outlets[-1,-1]=True
  geom={k:np.full(z.shape,v) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025,area_km2=.000625).items()};captured=[]
  def stop(step,bed,rec):captured.append(bed.copy());return True
  _,rr=E.erode(z,geom=geom,protect=prot,outlets=outlets,params=dict(K=5e-7,D=.002,dt=20000.,n_steps=1),routing='dinf',stop=stop)
  assert len(captured)==1 and captured[0].dtype==np.float64 and np.array_equal(captured[0][prot],z[prot]) and np.isfinite(captured[0]).all()
  assert abs(rr['steps'][0]['balance_err'])<=.001
  # Read-only interval formula fixture versus actual E7 conditional arithmetic.
  tree=ast.parse((here/'_scratch/holistic_process_interval_20261103.py').read_text(encoding='utf-8'));fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='intervals');env=dict(np=np,njit=njit);exec(compile(ast.Module(body=[fn],type_ignores=[]),'<interval-fixture>','exec'),env)
  h=z.size;order=np.arange(h,dtype=np.int32);zz=np.arange(h,dtype=float)*.001+400;rz1=np.arange(h,dtype=np.int64)-1;rz2=np.maximum(rz1-1,-1);ww1=np.full(h,.6);ww2=np.full(h,.4);dd=np.full(h,.025);acc=np.linspace(10.,1.,h);un=np.zeros(h,bool);pr=np.zeros(h,bool)
  # Includes one actual uphill receiver even though its routing rank is lower.
  zz[30]=zz[29]-.02
  lo,hi,_=env['intervals'](order,zz,rz1,rz2,ww1,ww2,dd,dd,acc,un,pr);actual=zz.copy()
  E.incise_implicit_dinf(order,rz1,rz2,ww1,ww2,actual,acc,dd,dd,pr,np.full(h,5e-7*.75),.5,20000.,np.zeros(h))
  assert np.array_equal(lo,hi) and np.array_equal(lo,actual)
  old=ev/'holistic_physical_profile_20261103';cfg=read(old/'profile.json');contract=read(old/'contract.json');row=contract['stages']['stageF'];generation='hp25_20261103_r2';cfg['output']=str(rf/generation);cfg['attempt']=5;profile=out/'profile.json';cfg['contract']=str(out/'contract.json')
  command=['l3_plains_stage_v93.py','--fine-review',str(profile),'--out',cfg['output']]
  inv=read(row['family_inventory']['path']);inv['generation_id']=generation;row['family_inventory']=save('inventory.json',inv);row['generation_id']=generation
  usage=read(row['reference_usage_ledger']['path'])
  for e in usage['entries']:
   if e['status']=='planned':e['generation_id']=generation;e['usage_id']=e['usage_id'].replace('lp_rolling_gis_25m_20261103_physical1',generation)
  row['reference_usage_ledger']=save('usage.json',usage)
  proof=read(old/'before_proof.json');proof['command_sha256']=digest(command);usagecheck=C._earth_usage(row,contract['families'],row['families'],'stageF',lambda a:Path(a['path']));proof['reuse_assessment'].update(usagecheck);row['before']=save('before_proof.json',proof);row['after']=dict(path=str(out/'after_proof.json'))
  save('contract.json',contract);save('profile.json',cfg)
  C.earth_reference_evidence(cfg['contract'],'stageF','before',command,input_hashes=cfg['inputs'],project=root)
  cachefiles=list((work/'n').rglob('*'));length=max(len(str(p))+37 for p in cachefiles if p.is_file())
  save('READBACK.json',dict(status='SHORT_CACHE_REAL_ENGINE_QUALIFIED',engine_fixture=rr,interval_fixture_exact=True,cache_path=str(work/'n'),conservative_cache_temporary_path_max=length,profile_sha256=sha(profile),same_terrain_inputs=True,same_process_equations=True,prior_failure_preserved=True,physical_steps_completed=0,layouts=0))
  print('Short cache and unchanged engine real-backend fixture passed; retry prepared',flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
