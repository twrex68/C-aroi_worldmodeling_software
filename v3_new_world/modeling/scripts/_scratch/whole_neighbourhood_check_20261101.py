"""Source method qualification; no target terrain or exact-copy admission.
REUSE CHECK: F70 extends F69 ownership; same gradient join and basin-spill fit;
six accepted 25m samples; assessment's physical band widths/context inset.
"""
import os,json,hashlib,time,contextlib
from pathlib import Path
import numpy as np
from scipy import ndimage
import l3_plains_stage_v70 as F
import l3_source_support_v20 as S
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'whole_neighbourhood_check_20261101';work=ev/'_w_whole_neighbourhood_check_20261101';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,obj):
 with (out/name).open('x') as f:json.dump(obj,f,indent=2);f.flush();os.fsync(f.fileno())
def pack(name,obj):
 with (out/name).open('xb') as f:np.savez_compressed(f,**obj);f.flush();os.fsync(f.fileno())
 with np.load(out/name) as d:assert all(np.array_equal(d[k],v,equal_nan=True) for k,v in obj.items())
 return sha(out/name)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'fine_gis_sampling_20261101';receipt=json.loads((src/'READBACK.json').read_text());assert sha(src/'sampled_sources.npz')==receipt['payload_sha256']
  banks=[];placements=[];turns=[0,1,2,3,0,1]
  rotations=[np.array(m,int) for m in (((1,0),(0,1)),((0,-1),(1,0)),((-1,0),(0,-1)),((0,1),(-1,0)))]
  with np.load(src/'sampled_sources.npz') as d:
   for i,ref in enumerate(receipt['references']):
    z=d[ref['id']+'_25m'];assert z.shape==(240,240)
    core=np.zeros(z.shape,bool);core[48:-48,48:-48]=True
    banks.append(dict(id=ref['id'],height_m=z,core=core,step_m=25.))
    corners=np.array([[0,0],[0,239],[239,0],[239,239]])@rotations[turns[i]].T
    shift=np.array([i//3*192,i%3*192])-corners.min(axis=0)
    placements.append(dict(bank_index=i,quarter_turn=turns[i],shift_yx=shift.tolist()))
  arrays,report=F.prepare_earth_neighbourhood_field(banks,placements,(432,624));input_sha=pack('source_context.npz',arrays);save('INPUT.json',dict(**report,payload_sha256=input_sha))
  v=arrays['valid'];h,w=v.shape;yy,xx=np.indices(v.shape);terminal=(h-2)*w+w-2
  base=100.+.1*np.hypot(yy-(h-2),xx-(w-2));base[~v]=np.nan;free=v.copy();free.ravel()[terminal]=False
  gx=arrays['east_difference_m'];gy=arrays['south_difference_m'];args=(base,v,~free,gx,gy,np.ones_like(gx),np.ones_like(gy))
  proposal,first=F.join_earth_gradients(*args,maxiter=6000);pack('projection.npz',dict(proposal=proposal,base=base))
  metric={k:np.full(v.shape,value,np.float32) for k,value in dict(gyy=.025,gxy=0,gyx=0,gxx=.025).items()}
  before=S.raw_drainage_transfer(base,v,metric);assert np.all(before['terminals'][v]==terminal)
  witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,v,free,before,terminal,metric,routing_method='basin_spill')
  pack('witness.npz',dict(witness=witness,edges=edges,drops=drops));save('PREFIT.json',dict(projection=first,witness=proof))
  fitted,fit=F.join_earth_gradients(*args,drainage_edges=edges,minimum_drop_m=drops,drainage_witness_m=witness,constraint_tol_m=proof['suggested_constraint_tolerance_m'],constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=150.)
  payload=pack('fitted.npz',dict(fitted=fitted,proposal=proposal,base=base,valid=v,free=free))
  raw=S.raw_drainage_transfer(fitted,v,metric);terminal_changes=int(np.sum(raw['terminals'][v]!=terminal));rows=[];crops={}
  for uid,(bank,p) in enumerate(zip(banks,placements),1):
   z=bank['height_m'];y,x=np.indices(z.shape);coords=np.stack((y,x),-1)@rotations[p['quarter_turn']].T+p['shift_yx'];ty,tx=coords[...,0],coords[...,1]
   own=arrays['owner'][ty,tx]==uid;core=bank['core'];assert own[core].all()
   restored=fitted[ty,tx];crops[bank['id']+'_source']=z;crops[bank['id']+'_fitted']=restored;crops[bank['id']+'_owned']=own
   bands=[]
   for low,high in ((150,300),(300,600),(600,1200)):
    sigmas=[low/100.,high/100.];radius=int(4*max(sigmas)+.5);support=ndimage.binary_erosion(own,iterations=radius)&core
    expected=ndimage.gaussian_filter(z.astype(float),sigmas[0])-ndimage.gaussian_filter(z.astype(float),sigmas[1])
    actual=ndimage.gaussian_filter(np.nan_to_num(restored),sigmas[0])-ndimage.gaussian_filter(np.nan_to_num(restored),sigmas[1])
    bands.append(dict(wavelength_m=[low,high],supported_cells=int(support.sum()),std_ratio=float(actual[support].std()/expected[support].std()) if support.any() else None,correlation=float(np.corrcoef(expected[support],actual[support])[0,1]) if support.any() else None))
   rows.append(dict(id=bank['id'],core_cells=int(core.sum()),owned_cells=int(own.sum()),bands=bands))
  crop_sha=pack('comparison_samples.npz',crops)
  save('READBACK.json',dict(status='WHOLE_CONTEXT_METHOD_CHECK_NOT_TARGET_ADMISSION',references=rows,terminal_changes=terminal_changes,input_sha256=input_sha,payload_sha256=payload,comparison_sha256=crop_sha,source_sha256=receipt['payload_sha256'],fit=fit,producer_sha256=sha(F.__file__),script_sha256=sha(__file__),terrain_attempts=0,layouts=0,limitations=report['limitations']))
  print(json.dumps(dict(terminal_changes=terminal_changes,references=rows)),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
