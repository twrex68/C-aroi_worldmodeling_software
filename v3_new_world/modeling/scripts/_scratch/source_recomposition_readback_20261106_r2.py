"""Recover/read completed composition, then diagnose actual scalar morphology.
REUSE CHECK: earth_branch_composition_readback_20261101, F70/F105 gradient
integration and whole-context comparison support. No recomposition rerun,
terrain attempt, physical erosion, native-data edit or unqualified admission.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,time,argparse
ap=argparse.ArgumentParser();ap.add_argument('--composition',required=True);ap.add_argument('--out',required=True);ap.add_argument('--work',required=True);args=ap.parse_args()
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=Path(args.out);work=Path(args.work);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def pack(name,a):
 p=out/name
 with p.open('xb') as f:np.savez_compressed(f,**a);f.flush();os.fsync(f.fileno())
 with np.load(p) as f:
  for k,v in a.items():assert np.array_equal(f[k],v,equal_nan=True)
 return sha(p)
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 import l3_plains_stage_v106 as F
 import l3_source_support_v27 as S
 src=Path(args.composition);comp=read(src/'COMPOSITION.json');assert sha(src/'branch_graph.npz')==comp['payload_sha256'];inputs=read(src/'INPUTS.json');banks=[]
 for entry in inputs['references']:
  for p,k in (('grid','grid_sha256'),('routing','routing_sha256'),('binding','binding_sha256')):assert sha(entry[p])==entry[k]
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:eligible=f['eligible']
  with np.load(entry['routing']) as f:receivers=f['receivers'];labels=f['labels'];routing=f['routing_height_m']
  banks.append(dict(id=entry['id'],height_m=z,eligible=eligible,receivers=receivers,labels=labels,routing_height_m=routing,step_m=25.))
 with np.load(src/'branch_graph.npz') as f:graph={k:f[k] for k in f.files}
 with np.load(src/'source_field.npz') as f:field={k:f[k] for k in f.files}
 replay,report=F.prepare_earth_branch_field(banks,graph,comp,context_collar_cells=48,replacement_context=True);assert all(np.array_equal(replay[k],field[k],equal_nan=True) for k in field);del replay
 coords=graph['coordinates_yx'];index={tuple(p):i for i,p in enumerate(coords)};assert len(index)==len(coords);ends=np.arange(len(coords));linked=graph['receivers']>=0;ends[linked]=graph['receivers'][linked]
 for _ in range(len(coords).bit_length()+1):ends=ends[ends]
 assert np.all(ends==comp['terminal_index']);cross=0
 for unit in comp['units']:
  bank=banks[unit['bank_index']];nodes=np.flatnonzero(graph['unit_ids']==unit['unit_id']);source=graph['source_indices'][nodes];assert len(np.unique(source))==len(source);rr=bank['receivers'].ravel()[source];yy,xx=np.divmod(rr,bank['height_m'].shape[1]);dest=np.column_stack((yy,xx))@np.array(unit['rotation']).T+unit['shift_yx'];expected=np.array([index[tuple(q)] for q in dest]);assert np.array_equal(graph['receivers'][nodes],expected);cross+=int(np.sum(graph['unit_ids'][expected]!=unit['unit_id']))
 save('RECOVERY.json',dict(status='CORRECTED_CONTEXT_REPLAY_EXACT; PRIOR_FIELDS_PRESERVED',source_field_sha256=sha(src/'source_field.npz'),graph_sha256=sha(src/'branch_graph.npz'),field=report,complete_graph_closure=True,cross_unit_edges=cross,all_original_input_hashes_unchanged=True,original_owner_state='WORKER_EXITED',source_recomputed=False))
 valid=field['valid'];base=np.full(valid.shape,100.);held=~valid.copy();held.ravel()[int(field['terminal'])]=True;gx=field['east_difference_m'];gy=field['south_difference_m'];start=time.monotonic()
 proposal,fit=F.join_earth_gradients(base,valid,held,gx,gy,np.ones_like(gx),np.ones_like(gy),maxiter=6000,gradient_preconditioner='pyamg_5_3_0')
 payload=pack('projection.npz',dict(height_m=proposal,valid=valid));save('PROJECTION.json',dict(fit=fit,payload_sha256=payload,seconds=time.monotonic()-start));print('projection saved',valid.shape,valid.sum(),time.monotonic()-start,flush=True)
 rows=[];crops={}
 for unit in comp['units']:
  uid=unit['unit_id'];bank=banks[unit['bank_index']];own=field['owner']==uid;ty,tx=np.nonzero(own);sy=field['source_y'][own];sx=field['source_x'][own];y0,y1=int(sy.min()),int(sy.max())+1;x0,x1=int(sx.min()),int(sx.max())+1;source=bank['height_m'][y0:y1,x0:x1].astype(float);restored=np.zeros(source.shape);mask=np.zeros(source.shape,bool);restored[sy-y0,sx-x0]=proposal[ty,tx];mask[sy-y0,sx-x0]=True;bands=[]
  for lo,hi in ((150,300),(300,600),(600,1200)):
   sig0,sig1=lo/100.,hi/100.;radius=int(4*sig1+.5);support=ndimage.binary_erosion(mask,iterations=radius,border_value=0)
   before=ndimage.gaussian_filter(source,sig0)-ndimage.gaussian_filter(source,sig1);after=ndimage.gaussian_filter(restored,sig0)-ndimage.gaussian_filter(restored,sig1)
   bands.append(dict(wavelength_m=[lo,hi],fully_supported_cells=int(support.sum()),ratio=float(after[support].std()/before[support].std()) if support.any() and before[support].std()>0 else None,correlation=float(np.corrcoef(before[support],after[support])[0,1]) if support.sum()>1 else None))
  ident=bank['id'];crops[ident+'_source']=source;crops[ident+'_adapted']=restored;crops[ident+'_owned']=mask
  rows.append(dict(id=ident,source_bbox_yxyx=[y0,y1,x0,x1],owned_area_km2=float(own.sum()*.025**2),retained_branch_area_km2=float(np.sum(graph['unit_ids']==uid)*.025**2),bands=bands))
 metric={k:np.full(valid.shape,val,np.float32) for k,val in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};actual=S.raw_drainage_transfer(proposal,valid,metric);edges=field['prescribed_edges'];drops=proposal.ravel()[edges[:,0]]-proposal.ravel()[edges[:,1]]
 csha=pack('comparison_samples.npz',crops)
 save('READBACK.json',dict(status='RECOMPOSED_SCALAR_DIAGNOSTIC_NOT_TERRAIN_ADMISSION',references=rows,projection_sha256=payload,comparison_sha256=csha,source_field_sha256=sha(src/'source_field.npz'),shape=list(valid.shape),valid_cells=int(valid.sum()),raw_terminal_cells=int(np.sum(valid&(actual['receivers']<0))),interior_raw_pit_cells=int(np.sum(valid&~actual['edge']&(actual['receivers']<0))),prescribed_edges=len(edges),prescribed_nondescending_edges=int(np.sum(drops<=0)),replacement_count=len(comp['branch_replacement_history']),physical_steps=0,terrain_attempts=0,layouts=0,limitations=['No constrained drainage fit or actual Cëaroi placement.','Missing comparison support is unknown, never a passing fidelity result.','Different branch identities do not certify visual novelty or natural joins.','Conditioned source routing is not a claim original depressions are errors.']))
 print(json.dumps(rows),flush=True)
