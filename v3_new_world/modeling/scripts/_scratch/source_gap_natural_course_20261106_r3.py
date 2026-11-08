"""Correct Nebraska test placement using its acquired detailed aerial image.
REUSE CHECK: saved original source/raw graph and same exact test window/gap.
The photographed natural valley is a proposed test, not authored geography.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_gap_cases_20261106_r3';work=ev/'_w_sgcn_20261106_r3';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from rasterio.transform import Affine
 from rasterio.warp import transform
 report=read(ev/'source_gap_cases_20261106/READBACK.json');case=next(c for c in report['references'] if c['id']=='nebraska_loess');im=next(r for r in read(ev/'source_gap_imagery_20261106_r3/READBACK.json')['references'] if r['id']==case['id']);assert sha(im['path'])==im['sha256']
 # Observed winding vegetated valley west of the straight N-S road; the
 # selected photo point is retained explicitly for reproducible visual audit.
 pixel=np.array([768.,1152.]);bounds=im['source']['bounds'];mx=bounds[0]+pixel[0]/2048*(bounds[2]-bounds[0]);my=bounds[3]-pixel[1]/2048*(bounds[3]-bounds[1]);x,y=transform(im['source']['crs'],case['geometry']['target_crs_wkt'],[mx],[my]);t=Affine(*case['geometry']['target_transform'][:6]);sx,sy=(~t)*(x[0],y[0]);sourcepoint=np.array([int(round(sy-.5)),int(round(sx-.5))])
 entry=next(e for e in read(ev/'source_context_repair_20261106/INPUTS.json')['references'] if e['id']==case['id'])
 with np.load(entry['grid']) as f:z=f['height_m']
 with np.load(entry['binding']) as f:rr=f['receivers'];eligible=f['eligible']
 with np.load(ev/'source_water_inventory_20261106/water_overlap.npz') as f:known=eligible&~f['nebraska_loess_mapped_water']
 # Snap only within one25mcell around the photographic point, to the lowest
 # observed ground sample. This is a source-selection convention, not a fit.
 py,px=sourcepoint;local=z[py-1:py+2,px-1:px+2].copy();local[~known[py-1:py+2,px-1:px+2]]=np.inf;iy,ix=np.unravel_index(np.argmin(local),local.shape);py,px=py-1+iy,px-1+ix;node=py*z.shape[1]+px
 def longest(z,rr,known,w):
  up=np.zeros(len(z));donor=np.full(len(z),-1,np.int64)
  for p in np.argsort(z)[::-1]:
   q=rr[p]
   if q>=0 and known[p] and known[q]:
    value=up[p]+25*np.hypot(p//w-q//w,p%w-q%w)
    if value>up[q]:up[q]=value;donor[q]=p
  return donor
 donor=longest(z.ravel(),rr.ravel(),known.ravel(),z.shape[1]);a,b,c,d=case['source_bbox_yxyx']
 with np.load(case['truth']) as f:truth=f['height_m'];oldhole=f['hidden'];oldcourse=f['course_yx']
 yy,xx=np.nonzero(oldhole);k=int(np.argmin((yy-yy.mean())**2+(xx-xx.mean())**2));oldanchor=np.array([yy[k],xx[k]]);newanchor=np.array([py-a,px-c]);delta=newanchor-oldanchor;hy,hx=yy+delta[0],xx+delta[1];assert hy.min()>=1 and hx.min()>=1 and hy.max()<truth.shape[0]-1 and hx.max()<truth.shape[1]-1;hole=np.zeros(truth.shape,bool);hole[hy,hx]=True;assert hole.sum()==oldhole.sum()==706 and known[a:b,c:d].all()
 before=[];cur=node
 while cur>=0:
  y,x=divmod(cur,z.shape[1])
  if not(a<=y<b and c<=x<d):break
  before.append([y-a,x-c]);cur=int(donor[cur])
 path=list(reversed(before));cur=int(rr.ravel()[node])
 while cur>=0:
  y,x=divmod(cur,z.shape[1])
  if not(a<=y<b and c<=x<d):break
  path.append([y-a,x-c]);cur=int(rr.ravel()[cur])
 path=np.array(path,int);assert len(path)>2;distance=np.r_[0,np.cumsum(25*np.hypot(np.diff(path[:,0]),np.diff(path[:,1])))];observed=truth.copy();observed[hole]=np.nan
 for name,arrays in [('nebraska_loess_truth.npz',dict(height_m=truth,hidden=hole,course_yx=path,distance_m=distance)),('nebraska_loess_observations.npz',dict(height_m=observed,observed=~hole,spacing_m=np.array(25.)))]:
  with (out/name).open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 case.update(truth=str(out/'nebraska_loess_truth.npz'),truth_sha256=sha(out/'nebraska_loess_truth.npz'),observations=str(out/'nebraska_loess_observations.npz'),observations_sha256=sha(out/'nebraska_loess_observations.npz'),raw_course_length_m=float(distance[-1]),manual_photo_point_xy=pixel.tolist(),photo_sha256=im['sha256'],source_anchor_yx=[int(py),int(px)],gap_translation_yx=delta.tolist(),reason='Prior raw-D8 selection followed roadside drainage; proposed natural valley visible west of road. Same window and unscaled gap shape.',visual_review_pending=True)
 report['status']='CORRECTED_NATURAL_VALLEY_CASE_PENDING_VISUAL_REVIEW';report['prior_case_preserved']=str(ev/'source_gap_cases_20261106/READBACK.json')
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(dict(source_anchor=case['source_anchor_yx'],gap_translation=case['gap_translation_yx'],course_m=distance[-1],unchanged_truth_height_array=True)),flush=True)
