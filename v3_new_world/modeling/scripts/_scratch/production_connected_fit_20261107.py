"""Fit accepted actual-target guidance through the existing gradient solver.
REUSE CHECK: F120 inherits F119/F90 join_earth_gradients and approved PyAMG;
source26 actual metric; S26 raw drainage. Candidate6, no additional erosion,
no new solver and no arbitrary fixed placeholder perimeter. Saved output is
unreleased evidence pending independent morphology/drainage/repetition checks.
"""
from pathlib import Path
import os,json,hashlib,time,sys,traceback,contextlib
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
src=ev/'production_connected_sampling_20261107';out=ev/'production_connected_fit_20261107';work=ev/'_w_pcf_20261107';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def pack(name,data):
 with (out/name).open('xb') as f:np.savez_compressed(f,**data);f.flush();os.fsync(f.fileno())
 with np.load(out/name) as f:assert all(np.array_equal(f[k],v,equal_nan=True) for k,v in data.items())
 return sha(out/name)
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import l3_plains_stage_v120 as F
 import l3_source_support_v26 as S
 import cearoi_s12_sheet_geom_v3 as G
 ledger=read(ev/'repair25_approved_cycle_20261101.json');assert ledger['candidate_attempts_used']==6 and ledger['production_focused_plan_20261106']['connected_adaptation']['author_review']['approved']
 r=read(src/'READBACK.json');inp=read(src/'INPUTS.json');assert sha(src/'target_guidance.npz')==r['payload_sha256'] and r['unsupported_cells']==0 and r['all_required_source_nodes_supported']
 with np.load(src/'target_guidance.npz') as f:d={k:f[k] for k in f.files}
 valid=d['valid'];held=d['authored_fixed']|~valid;anchor=tuple(inp['anchor_yx']);assert valid[anchor] and d['authored_fixed'].sum()==1
 base=d['baseline_m'].astype(float);base[valid]=d['seed'][valid];base[anchor]=inp['anchor_height_m'];gx=d['east_difference_m'];gy=d['south_difference_m']
 save('INPUTS.json',dict(sampling_sha256=sha(src/'READBACK.json'),guidance_sha256=r['payload_sha256'],producer_sha256=sha(F.__file__),window_yxyx=inp['window_yxyx'],anchor_yx=list(anchor),anchor_height_m=inp['anchor_height_m'],valid_cells=int(valid.sum()),fixed_geographic_cells=1,terrain_attempt=6,physical_steps=0,outer_boundary='open observation extent, not fixed authored terrain or a qualified receiving bank'))
 events=[]
 def observe(e):
  arrays={k:v for k,v in e.items() if isinstance(v,np.ndarray)};brief={k:v for k,v in e.items() if k not in arrays};events.append(brief)
  if arrays:brief['payload_sha256']=pack('iterate_%02d.npz'%len(events),arrays)
  save('event_%02d.json'%len(events),brief);print(json.dumps(brief),flush=True)
 start=time.perf_counter();z,report=F.join_earth_gradients(base,valid,held,gx,gy,np.ones_like(gx),np.ones_like(gy),gradient_preconditioner='pyamg_5_3_0',gradient_observer=observe)
 fit_seconds=time.perf_counter()-start
 assert np.array_equal(z[held],base[held]) and z[anchor]==inp['anchor_height_m']
 payload=pack('fitted.npz',dict(height_m=z,valid=valid,authored_fixed=d['authored_fixed'],source_owner=d['owner']))
 save('FIT.json',dict(**report,payload_sha256=payload,fit_seconds=fit_seconds))
 # Do not infer a single receiving outlet for the whole context. Internal
 # depressions and outward contacts are separately reported without bed fill.
 y0,y1,x0,x1=inp['window_yxyx'];sr=read(ev/'production_single_support_20261103/READBACK.json');metric=G.sheet_geom('lp',frame=sr['frame']).geom_grid(np.arange(y0,y1),np.arange(x0,x1))
 raw=S.raw_drainage_transfer(z,valid,metric);receivers=raw['receivers'];terminals=np.flatnonzero(valid.ravel()&(receivers.ravel()<0));edge=raw['edge'].ravel();internal=terminals[~edge[terminals]];dest=raw['terminals'];pitmask=valid&np.isin(dest,internal)
 route_sha=pack('raw_routing.npz',raw)
 save('READBACK.json',dict(status='FITTED_CANDIDATE_REQUIRES_INDEPENDENT_CHECKS',payload_sha256=payload,routing_sha256=route_sha,fit_seconds=fit_seconds,valid_cells=int(valid.sum()),raw_internal_terminals=len(internal),cells_draining_to_internal_terminals=int(pitmask.sum()),raw_boundary_terminals=int(edge[terminals].sum()),anchor_height_preserved=True,anchor_raw_receiver=int(receivers[anchor]),terrain_attempt=6,layouts=0,physical_steps=0,limitations=['Open source context is not a complete production receiving extent.','No source routing graph or coarse placeholder path was imposed as authored drainage.','Natural joins, connected detail and recognizable repetition still require independent saved-output checks.','No pit fill, physical erosion, final terrain release or regional rollout.']))
 print('fit seconds',fit_seconds,'internal terminals',len(internal),'affected cells',pitmask.sum(),flush=True)
