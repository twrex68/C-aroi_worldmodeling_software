"""Couple all six actual source gradients to a fixed-frame engineering bed.
REUSE CHECK: saved v22 source gradients, v27 witness, v24 constrained fit,
source-support v19 raw transfer and F5 v4 bands. V29 optional approved Clarabel backend; unchanged equations, source fixture and gates. No pilot.
"""
import argparse,json,hashlib,os,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v28 as OLD
import l3_plains_stage_v29 as F
from scipy.optimize import minimize,LinearConstraint
import l3_source_support_v19 as S
import cearoi_f5_metrics_v4 as M
ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--out',required=True)
a=ap.parse_args();source=Path(a.source);out=Path(a.out);out.mkdir();start=time.perf_counter()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
# Independent dense optimum and exact disabled path before the actual-source run.
y,x=np.indices((4,5));bb=(10-y-x*.25).astype(float);hh=np.zeros(bb.shape,bool);hh[-1]=True
xx=np.zeros((4,4));yy=np.full((3,5),2.);ii=np.arange(bb.size).reshape(bb.shape)
ee=np.column_stack((ii[:-1].ravel(),ii[1:].ravel()));dd=np.full(len(ee),.2)
aa=(bb,np.ones(bb.shape,bool),hh,xx,yy,np.ones_like(xx),np.ones_like(yy));kw=dict(drainage_edges=ee,minimum_drop_m=dd,drainage_witness_m=bb)
o=OLD.join_earth_gradients(*aa,**kw);n=F.join_earth_gradients(*aa,**kw)
assert np.array_equal(o[0],n[0]) and o[1]==n[1]
adapted,ar=F.join_earth_gradients(*aa,**kw,constraint_quadratic_solver='clarabel')
ff=~hh.ravel();lookup=np.full(bb.size,-1);lookup[ff]=np.arange(ff.sum());C=np.zeros((len(ee),ff.sum()));offset=np.zeros(len(ee))
for k,(p,q) in enumerate(ee):
 for node,sign in ((p,1),(q,-1)):
  if ff[node]:C[k,lookup[node]]+=sign
  else:offset[k]+=sign*bb.ravel()[node]
def objective(values):
 h=bb.copy();h.ravel()[ff]=values;return .5*(np.sum((np.diff(h,axis=1)-xx)**2)+np.sum((np.diff(h,axis=0)-yy)**2))
ref=minimize(objective,bb.ravel()[ff],method='SLSQP',constraints=[LinearConstraint(C,dd-offset,np.inf)],options=dict(ftol=1e-11,maxiter=1000))
assert ref.success and np.max(abs(ref.x-adapted.ravel()[ff]))<2e-5
checks=['fixed_penalty_array_and_report_exact','clarabel_independent_constrained_optimum']
receipt=json.loads((source/'READBACK.json').read_text())
assert sha(source/'joined_sources.npz')==receipt['payload_sha256']
with np.load(source/'joined_sources.npz') as d:atlas=d['source_atlas'];gx=d['desired_east'];gy=d['desired_south']
h,w=atlas.shape;y,x=np.indices(atlas.shape);base=100.+.1*(h-1-y)+.01*abs(x-w//2)
valid=np.ones(base.shape,bool);free=np.zeros(base.shape,bool);free[3:-3,3:-3]=True
metric={k:np.full(base.shape,v,np.float32) for k,v in dict(gyy=.075,gxy=0,gyx=0,gxx=.075).items()}
baseline=S.raw_drainage_transfer(base,valid,metric);terminal=(h-1)*w+w//2
assert np.all(baseline['terminals']==terminal)
proposal,first=F.join_earth_gradients(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy))
witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,valid,free,baseline,terminal,metric)
with (out/'initial_witness.npz').open('xb') as f:
 np.savez_compressed(f,base=base,proposal=proposal,witness=witness,edges=edges,drops=drops);f.flush();os.fsync(f.fileno())
with np.load(source.parent/'source_guided_fit_20261031_r3'/'initial_witness.npz') as prior:
 assert all(np.array_equal(prior[k],v) for k,v in dict(base=base,proposal=proposal,witness=witness,edges=edges,drops=drops).items())
S.verify_drainage_transfer(base,witness,valid,free,metric)
print(json.dumps(dict(phase='fitting_six_sources',witness=proof)),flush=True)
fitted,fit=F.join_earth_gradients(base,valid,~free,gx,gy,np.ones_like(gx),np.ones_like(gy),
 drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,
 constraint_tol_m=proof['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel')
# Save BEFORE independent checks, so a red gate preserves its exact artifact.
p=out/'source_guided_fit.npz'
with p.open('xb') as f:np.savez_compressed(f,base=base,proposal=proposal,witness=witness,fitted=fitted,edges=edges,drops=drops);f.flush();os.fsync(f.fileno())
with np.load(p) as d:
 assert all(np.array_equal(d[k],v) for k,v in dict(base=base,proposal=proposal,witness=witness,fitted=fitted,edges=edges,drops=drops).items())
 saved=d['fitted'];stored_edges=d['edges'];stored_drops=d['drops']
assert np.array_equal(saved[~free],base[~free])
actual=saved.ravel()[stored_edges[:,0]]-saved.ravel()[stored_edges[:,1]]
assert (actual>0).all() and np.all(actual+proof['suggested_constraint_tolerance_m']>=stored_drops)
transfer=S.verify_drainage_transfer(base,saved,valid,free,metric)
core=np.zeros((72,72),bool);core[16:-16,16:-16]=True;comparisons=[]
for i,ident in enumerate(('nebraska_loess','kansas_west','georgia_plain','uruguay_lomadas','campina_cordoba','campina_guadalete')):
 row,col=divmod(i,3);sl=np.s_[row*72:(row+1)*72,col*72:(col+1)*72]
 values={key:M.band_rms(z[sl],.075,((.3,1.2),),core) for key,z in [('source',atlas),('proposal',proposal),('fitted',saved)]}
 comparisons.append(dict(id=ident,supported_0p3_to_1p2_km_band_rms_m=values))
r=dict(status='COUPLED_SOURCE_WITNESS_FIT_CHECK_PASS_NOT_TERRAIN',checks=checks,payload_sha256=sha(p),source_sha256=sha(source/'joined_sources.npz'),
 source_receipt_sha256=sha(source/'READBACK.json'),producer_sha256=sha(F.__file__),script_sha256=sha(__file__),
 unconstrained=first,witness=proof,fit=fit,independent_saved_transfer=transfer,comparisons=comparisons,seconds=time.perf_counter()-start,
 terrain_attempts=0,limitations=['Synthetic fixed receiving bed, not actual Cearoi placement or grade.','Band statistics are descriptive, not morphology or novelty acceptance.','No new picture or final source-bank qualification.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(r,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(r),flush=True)
