"""Select known-ground valley tests before missing-terrain reconstruction.
REUSE CHECK: F104 exact windows, saved raw-D8 bindings, existing course-length
diagnostic. No filling or fitting. Truth is saved separately from observations.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_cases_20261106';work=ev/'_w_sgc_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,j):
 with (out/n).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from numba import njit
 from scipy import ndimage
 import l3_plains_stage_v108 as F
 ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_receiving_plan']['variety_repair'];assert approval['gap_reconstruction_qualification']['approved']
 water=ev/'source_water_inventory_20261106/water_overlap.npz';assert sha(water)==approval['water_surface_review']['mask_sha256']
 with np.load(water) as f:wm={k:f[k] for k in f.files}
 reach=read(ev/'source_reach_imagery_20261106/READBACK.json');course=np.array(reach['source_course_yx']);labelgrid=wm['nebraska_loess_waterbody_labels'];course_labels=labelgrid[course[:,0],course[:,1]];labs,counts=np.unique(course_labels[course_labels>0],return_counts=True);lake=int(labs[np.argmax(counts)]);yy,xx=np.nonzero(labelgrid==lake);y0,y1,x0,x1=int(yy.min()),int(yy.max()+1),int(xx.min()),int(xx.max()+1);template=labelgrid[y0:y1,x0:x1]==lake;th,tw=template.shape;margin=(max(th,tw)+1)//2;wh,ww=th+2*margin,tw+2*margin
 ty,tx=np.nonzero(template);k=int(np.argmin((ty-ty.mean())**2+(tx-tx.mean())**2));anchor=np.array([ty[k]+margin,tx[k]+margin]);hole=np.pad(template,margin)
 @njit(cache=False)
 def lengths(z,rr,dry,h,w):
  asc=np.argsort(z);down=np.zeros(len(z));up=np.zeros(len(z));donor=np.full(len(z),-1,np.int64)
  for p in asc:
   q=rr[p]
   if q>=0 and dry[p] and dry[q]:down[p]=down[q]+25*np.hypot(p//w-q//w,p%w-q%w)
  for p in asc[::-1]:
   q=rr[p]
   if q>=0 and dry[p] and dry[q]:
    value=up[p]+25*np.hypot(p//w-q//w,p%w-q%w)
    if value>up[q]:up[q]=value;donor[q]=p
  return down,up,donor
 inputs=read(ev/'source_context_repair_20261106/INPUTS.json');catalog=read(ev/'source_variety_readback_20261105_r2/READBACK.json');rows=[]
 for entry in inputs['references']:
  ident=entry['id'];assert sha(entry['grid'])==entry['grid_sha256'];ref=next(r for r in catalog['references'] if r['id']==ident)
  with np.load(entry['grid']) as f:z=f['height_m']
  with np.load(entry['binding']) as f:eligible=f['eligible'];rr=f['receivers']
  known=eligible.copy()
  if ident+'_mapped_water' in wm:known &= ~wm[ident+'_mapped_water']
  permitted=F._earth_eligible_source_windows(known,z.shape,(wh,ww));possible=np.zeros(z.shape,bool);ys,xs=np.nonzero(permitted);possible[ys+anchor[0],xs+anchor[1]]=True
  if not possible.any():
   rows.append(dict(id=ident,status='NO_FULLY_OBSERVED_TEST_WINDOW',window_shape=[wh,ww]));continue
  down,up,donor=lengths(z.ravel(),rr.ravel(),known.ravel(),*z.shape);balance=np.minimum(up,down);score=np.where(possible.ravel(),balance,-1);node=int(np.argmax(score));cy,cx=divmod(node,z.shape[1]);a,b=cy-anchor[0],cx-anchor[1];truth=z[a:a+wh,b:b+ww].copy();assert known[a:a+wh,b:b+ww].all() and np.isfinite(truth).all()
  upstream=[];cur=node
  while cur>=0:
   py,px=divmod(cur,z.shape[1])
   if not (a<=py<a+wh and b<=px<b+ww):break
   upstream.append([py-a,px-b]);cur=int(donor[cur])
  path=list(reversed(upstream));cur=int(rr.ravel()[node])
  while cur>=0:
   py,px=divmod(cur,z.shape[1])
   if not (a<=py<a+wh and b<=px<b+ww):break
   path.append([py-a,px-b]);cur=int(rr.ravel()[cur])
  path=np.array(path,int);assert len(path)>2;distance=np.r_[0,np.cumsum(25*np.hypot(np.diff(path[:,0]),np.diff(path[:,1])))];observed=truth.copy();observed[hole]=np.nan
  # Strict separation: no hidden heights, source routing or target derivatives
  # in the solver-facing payload. Course belongs to independent review truth.
  tp=out/(ident+'_truth.npz');op=out/(ident+'_observations.npz')
  with tp.open('xb') as f:np.savez_compressed(f,height_m=truth,hidden=hole,course_yx=path,distance_m=distance);f.flush();os.fsync(f.fileno())
  with op.open('xb') as f:np.savez_compressed(f,height_m=observed,observed=~hole,spacing_m=np.array(25.));f.flush();os.fsync(f.fileno())
  with np.load(op) as f:assert np.isnan(f['height_m'][hole]).all() and np.array_equal(f['height_m'][~hole],truth[~hole])
  row=dict(id=ident,status='NUMERICAL_KNOWN_GROUND_CASE_PENDING_IMAGERY_AND_VISUAL_REVIEW',truth=str(tp),truth_sha256=sha(tp),observations=str(op),observations_sha256=sha(op),source_grid=entry['grid'],source_sha256=entry['grid_sha256'],source_bbox_yxyx=[int(a),int(a+wh),int(b),int(b+ww)],test_window_m=[wh*25,ww*25],hidden_cells=int(hole.sum()),original_source_unchanged=sha(entry['grid'])==entry['grid_sha256'],raw_course_length_m=float(distance[-1]),upstream_supported_length_m=float(up[node]),downstream_supported_length_m=float(down[node]),mapped_water_screened=ident+'_mapped_water' in wm,geometry=ref['geometry'],imagery_qualification_pending=True)
  rows.append(row);print(ident,'window',row['test_window_m'],'course',row['raw_course_length_m'],flush=True)
 save('READBACK.json',dict(status='KNOWN_GROUND_CASES_REQUIRE_IMAGERY_REVIEW',references=rows,template_waterbody_label=lake,template_source_bbox_yxyx=[y0,y1,x0,x1],template_area_km2=float(template.sum()*.000625),collar_cells=margin,collar_basis='Half maximum gap bounding diameter; declared validation support, not a natural-bank prescription.',source_water_masks_sha256=sha(water),physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Non-US cases still need local imagery confirmation; no unflagged area is certified dry merely by missing water records.','Test source routing is independent truth and may not leak into reconstruction.','One reservoir-shape test per reference does not establish arbitrary-gap recovery or production novelty.']))
