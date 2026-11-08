"""Prepare the approved whole-landscape seed, never launch erosion.
REUSE CHECK: F79/F80 sampler and same normal equations, S23 support, approved
source_extent r2 bank/imagery, existing metrics v4. Context saved before scalar
integration to retain expensive sampling if a later stage fails.
"""
import os,json,hashlib,contextlib,sys,subprocess,time
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_seed_20261102';work=ev/'_w_holistic_seed_20261102'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'numba_cache')
import numpy as np
from scipy import ndimage
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v23 as S
import cearoi_f5_metrics_v4 as M
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def pack(name,data):
 path=out/name
 with path.open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(path) as d:assert set(d.files)==set(data) and all(np.array_equal(d[k],v,equal_nan=True) for k,v in data.items())
 return sha(path)
def record(name,data):
 with (out/name).open('x') as f:json.dump(data,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  started=time.monotonic();ledger=read(ev/'repair25_approved_cycle_20261101.json')
  assert ledger['holistic_proposal']['approved'] and ledger['layout_cap']==55
  subprocess.run([sys.executable,'-B','_s12_patchers/make_plains_stage_v80.py'],check=True,stdout=log,stderr=log)
  import l3_plains_stage_v79 as OLD
  import l3_plains_stage_v80 as F
  # Solver qualification: independently check the saved normal equation,
  # agreement with the existing CG solution, default null, rejected geometry.
  y,x=np.indices((37,41));base=(200.+.1*x-.05*y).astype(float)
  target=base+3*np.sin(x*.17)*np.cos(y*.21);valid=np.ones(base.shape,bool)
  held=np.ones(base.shape,bool);held[2:-2,2:-2]=False
  gx=np.diff(target,axis=1);gy=np.diff(target,axis=0);cx=np.ones_like(gx);cy=np.ones_like(gy)
  old,oq=OLD.join_earth_gradients(base,valid,held,gx,gy,cx,cy)
  default,dq=F.join_earth_gradients(base,valid,held,gx,gy,cx,cy)
  direct,rq=F.join_earth_gradients(base,valid,held,gx,gy,cx,cy,rectangular_direct=True)
  assert np.array_equal(old,default) and oq==dq
  assert np.max(abs(direct-old))<1e-8 and np.array_equal(direct[held],base[held])
  error=np.zeros(base.shape);ex=np.diff(direct,axis=1)-gx;ey=np.diff(direct,axis=0)-gy
  error[:,:-1]-=ex;error[:,1:]+=ex;error[:-1]-=ey;error[1:]+=ey
  assert np.max(abs(error[~held]))<1e-10
  irregular=held.copy();irregular[15,16]=True
  try:F.join_earth_gradients(base,valid,irregular,gx,gy,cx,cy,rectangular_direct=True)
  except ValueError:pass
  else:raise AssertionError('Irregular direct solver accepted')
  record('SOLVER_QUALIFICATION.json',dict(default_bit_exact=True,max_direct_cg_delta_m=float(np.max(abs(direct-old))),
    independent_max_normal_residual=float(np.max(abs(error[~held]))),irregular_rejected=True,producer_sha256=sha(F.__file__)))
  print('Direct rectangular join qualified against existing equations/default path',flush=True)
  q=read(ev/'holistic_context_qualification_20261102_r2/READBACK.json')
  assert q['raw_dinf']['upstream_outside_context_cells']==0 and q['raw_dinf']['context_inflow_links_reaching_analysis']==0
  parent=ev/'tributary_inventory_20261031_v3';pr=read(parent/'TRIBUTARY.json')
  assert sha(parent/'native_support.npz')==pr['payload_sha256']==q['parent_payload_sha256']
  with np.load(parent/'native_support.npz') as d:native,closure=S.nested_source_support({k:d[k] for k in d.files},G.sheet_geom('lp'),[3407,5406])
  support,sq=S.prepare_fine_support(native,G.sheet_geom('lp'),q['frame'],12,6)
  assert support['valid'].all() and not support['source_protected'].any() and not support['water'].any()
  # All context pixels may adapt; the old basin-contained edit mask is an
  # analysis locator only, never a frozen interior fitting boundary.
  analysis=support['basin_touch'].copy();base=support['baseline_m'];valid=support['valid'];floor=support['minimum_m']
  source=ev/'source_extent_proposal_20261101_r2';sr=read(source/'READBACK.json')
  assert sha(source/'source_context.npz')==sr['payload_sha256']
  qualifications=read(ev/'distinct_context_20261101/READBACK.json')['qualification'];banks=[]
  with np.load(source/'source_context.npz') as d:
   for qual in qualifications:
    ident=qual['id'];mask=d[ident+'_proposed'];yy,xx=np.nonzero(mask)
    z=d[ident+'_height_m'][yy.min():yy.max()+1,xx.min():xx.max()+1].copy()
    assert np.isfinite(z).all()
    banks.append(dict(id=ident,height_m=z,step_m=25.,accepted_window_yx=qual['accepted_window_yx']))
  g=G.sheet_geom('lp',frame=q['frame']);lat,_=g.latlon(np.arange(base.shape[0]),np.zeros(base.shape[0]))
  dy,dx=g.nt.step_km(lat);dx=np.broadcast_to(dx,lat.shape)*1000
  support_sha=pack('support.npz',dict(baseline_m=base,minimum_m=floor,valid=valid,analysis=analysis))
  context_hashes={}
  def checkpoint(arrays,report,free):
   context_hashes['payload_sha256']=pack('source_context.npz',arrays)
   report.update(payload_sha256=context_hashes['payload_sha256'],qualification=qualifications,source_bank_sha256=sr['payload_sha256'])
   record('CONTEXT.json',report)
   print('Durable context checkpoint: '+str(len(report['placements']))+' source neighborhoods; elapsed '+str(time.monotonic()-started),flush=True)
  arrays,report=F.prepare_holistic_earth_seed(base,valid,analysis,banks,dx,25.,'rolling_dendritic:holistic:20261102',context_observer=checkpoint)
  seed_sha=pack('seed.npz',dict(seed_m=arrays['seed_m'],mutable=arrays['mutable'],analysis=analysis))
  z=arrays['seed_m'];owner=arrays['context_owner'];core=arrays['core_owner'];texture=arrays['source_texture_m']
  comparisons=[];samples={}
  for p in report['context']['placements'][:6]:
   ident=p['reference_id'];uid=p['unit_id'];y0,y1,x0,x1=p['bbox_yxyx'];sl=np.s_[y0:y1,x0:x1]
   same=owner[sl]==uid;region=core[sl]==uid;rows=[]
   for lo,hi in ((.15,.3),(.3,.6),(.6,1.2)):
    radius=int(hi/.025+.5);safe=region&(ndimage.minimum_filter(same.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0)
    if not safe.any():rows.append(dict(band_km=[lo,hi],status='UNSUPPORTED'));continue
    key=f'{lo}-{hi}km';aa=M.band_rms(texture[sl],.025,[(lo,hi)],safe)[key]
    bb=M.band_rms(z[sl],.025,[(lo,hi)],safe)[key]
    rows.append(dict(band_km=[lo,hi],source_std_m=aa,terrain_std_ratio=bb/aa,supported_cells=int(safe.sum())))
   comparisons.append(dict(id=ident,unit_id=uid,bands=rows))
   samples.update({ident+'_source':texture[sl],ident+'_terrain':z[sl],ident+'_baseline':base[sl],ident+'_owner':same,ident+'_core':region})
  comparison_sha=pack('comparison_samples.npz',samples)
  report.update(frame=q['frame'],closure=closure,seed_sha256=seed_sha,support_sha256=support_sha,
    context_sha256=context_hashes['payload_sha256'],comparison_sha256=comparison_sha,
    comparisons=comparisons,below_floor_cells=int(np.sum(z<floor)),minimum_height_m=float(z.min()),maximum_height_m=float(z.max()),
    boundary_changed_cells=int(np.sum(z[~arrays['mutable']]!=base[~arrays['mutable']])),
    full_source_context_pixels=int((owner>0).sum()),analysis_pixels=int(analysis.sum()),
    qualification=qualifications,producer_sha256=sha(F.__file__),script_sha256=sha(__file__),
    context_qualification_sha256=sha(ev/'holistic_context_qualification_20261102_r2/READBACK.json'),
    source_bank_sha256=sr['payload_sha256'],layouts=0,elapsed_seconds=time.monotonic()-started)
  record('READBACK.json',report)
  print(json.dumps({k:report[k] for k in ('status','elapsed_seconds','below_floor_cells','comparisons')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
