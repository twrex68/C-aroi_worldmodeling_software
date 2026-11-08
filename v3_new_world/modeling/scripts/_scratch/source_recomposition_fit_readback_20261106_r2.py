"""Independent fit readback before rendering/admission.
REUSE CHECK: earth_branch_fit_readback_v3, source_recomposition_readback_r2
band support and holistic_profile_integrity_readback near-numeric reach test.
No fitting, fill, erosion or source/terrain acceptance occurs here.
"""
from pathlib import Path
import json,os,hashlib,contextlib,argparse
ap=argparse.ArgumentParser();ap.add_argument('--fit',required=True);ap.add_argument('--out',required=True);ap.add_argument('--work',required=True);ap.add_argument('--context-ablation',action='store_true');args=ap.parse_args()
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=Path(args.out);work=Path(args.work);out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'readback.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 from numba import njit
 import l3_source_support_v27 as S
 @njit(cache=False)
 def lengths(order,rr,steps,flat):
  result=np.zeros(len(rr))
  for p in order:
   if flat[p]:result[p]=steps[p]+result[rr[p]]
  return result
 src=ev/'source_context_repair_20261106';fit=Path(args.fit);before=ev/'source_recomposition_readback_20261106_r2';receipt=read(fit/'READBACK.json');assert sha(fit/'fitted.npz')==receipt['payload_sha256'];comp=read(src/'COMPOSITION.json');inputs=read(src/'INPUTS.json')
 with np.load(src/'source_field.npz') as f:data={k:f[k] for k in f.files}
 with np.load(fit/'fitted.npz') as f:z=f['height_m'];valid=f['valid'];free=f['free'];edges=f['edges'];drops=f['drops']
 with np.load(fit/'prefit.npz') as f:base=f['base'];assert np.array_equal(f['valid'],valid)
 with np.load(before/'projection.npz') as f:initial=f['height_m']
 assert np.array_equal(z[~free],base[~free]);measured=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]];assert np.all(measured>0);tol=read(fit/'PREFIT.json')['witness']['suggested_constraint_tolerance_m'];assert np.all(measured+tol>=drops)
 metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw=S.raw_drainage_transfer(z,valid,metric);terminal=int(data['terminal']);all_at_terminal=bool(np.all(raw['terminals'][valid]==terminal))
 if not args.context_ablation:assert all_at_terminal
 rr=raw['receivers'].ravel();w=z.shape[1];p=np.arange(z.size);q=np.maximum(rr,0);step=25*np.hypot(q//w-p//w,q%w-p%w);step[rr<0]=1.;drop=z.ravel()-z.ravel()[q];flat=valid.ravel()&(rr>=0)&(drop>0)&(drop/step<=2e-6);runs=lengths(np.argsort(z.ravel()),rr,step,flat);worst=int(np.argmax(runs));course=[];cur=worst
 while flat[cur]:course.append(cur);cur=int(rr[cur])
 course.append(cur);coords=[list(map(int,np.unravel_index(k,z.shape))) for k in course]
 comparisons=[];samples={}
 for u in comp['units']:
  ident=u['reference_id'];entry=next(e for e in inputs['references'] if e['id']==ident);assert sha(entry['grid'])==entry['grid_sha256']
  with np.load(entry['grid']) as f:earth=f['height_m']
  own=data['owner']==u['unit_id'];ty,tx=np.nonzero(own);sy,sx=data['source_y'][own],data['source_x'][own];y0,y1=int(sy.min()),int(sy.max())+1;x0,x1=int(sx.min()),int(sx.max())+1;source=earth[y0:y1,x0:x1].astype(float);prior=np.zeros(source.shape);after=np.zeros(source.shape);mask=np.zeros(source.shape,bool);prior[sy-y0,sx-x0]=initial[ty,tx];after[sy-y0,sx-x0]=z[ty,tx];mask[sy-y0,sx-x0]=True;bands=[]
  for lo,hi in ((150,300),(300,600),(600,1200)):
   s0,s1=lo/100.,hi/100.;support=ndimage.binary_erosion(mask,iterations=int(4*s1+.5),border_value=0);arr=[ndimage.gaussian_filter(a,s0)-ndimage.gaussian_filter(a,s1) for a in (source,prior,after)];std=[float(a[support].std()) if support.any() else None for a in arr]
   bands.append(dict(wavelength_m=[lo,hi],fully_supported_cells=int(support.sum()),source_rms_m=std[0],before_rms_m=std[1],fitted_rms_m=std[2],ratio=std[2]/std[0] if std[0] else None,relative_to_accepted=std[2]/std[1] if std[1] else None,correlation=float(np.corrcoef(arr[0][support],arr[2][support])[0,1]) if support.sum()>1 else None))
  delta=(z-initial)[own];comparisons.append(dict(id=ident,source_bbox_yxyx=[y0,y1,x0,x1],owned_cells=int(own.sum()),bands=bands,fit_delta_m=[float(delta.min()),float(delta.max())],fit_delta_rms_m=float(np.sqrt(np.mean(delta**2)))))
  for key,a in (('source',source),('before',prior),('fitted',after),('owned',mask)):samples[ident+'_'+key]=a
 with (out/'comparison_samples.npz').open('xb') as f:np.savez_compressed(f,**samples);f.flush();os.fsync(f.fileno())
 save('READBACK.json',dict(status='INDEPENDENT_SOURCE_FIT_READBACK_NOT_MORPHOLOGY_ACCEPTANCE',fitted_sha256=sha(fit/'fitted.npz'),source_field_sha256=sha(src/'source_field.npz'),valid_cells=int(valid.sum()),held_exact=True,all_raw_d8_cells_at_terminal=all_at_terminal,cells_at_terminal=int(np.sum(raw['terminals'][valid]==terminal)),context_ablation_not_adopted=args.context_ablation,raw_interior_pits=int(np.sum(valid&~raw['edge']&(raw['receivers']<0))),raw_unintended_pits=int(np.sum(valid&(raw['receivers']<0)))-1,near_numeric_edges=int(flat.sum()),longest_connected_near_flat_m=float(runs.max()),longest_near_flat_course_yx=coords,near_flat_grade_diagnostic=2e-6,references=comparisons,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Numerical near-flat diagnostic is inherited, not a new geomorphology acceptance threshold.','Full Dinf, physical-bank, source novelty and visual continuity remain separate checks.','No regional reuse proof follows from a single compound.']))
 print(json.dumps(dict(longest_connected_near_flat_m=float(runs.max()),near_numeric_edges=int(flat.sum()),references=comparisons)),flush=True)
