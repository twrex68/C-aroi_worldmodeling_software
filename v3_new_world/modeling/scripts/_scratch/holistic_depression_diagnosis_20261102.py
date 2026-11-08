"""Attribute seed depressions before asking to build on the seed.
REUSE CHECK: same E4/E7 conditioning, saved six matched comparison windows,
independent readback. No fill applied, terrain attempt, renderer or new router.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'holistic_depression_diagnosis_20261102';work=ev/'_w_hd'
out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
import cearoi_erosion_v7 as E
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_seed_20261102';r=read(src/'READBACK.json')
  assert sha(src/'seed.npz')==r['seed_sha256'] and sha(src/'comparison_samples.npz')==r['comparison_sha256']
  with np.load(src/'seed.npz') as d:z=d['seed_m'];analysis=d['analysis'];mutable=d['mutable']
  factors=np.hypot(E.D8_DY,E.D8_DX)
  # Matched-source square-grid diagnostic; do not replace metric process check.
  whole=E.fill_epsilon(z,~mutable,1e-4,factors,False).reshape(z.shape)-z
  rows=[]
  with np.load(src/'comparison_samples.npz') as samples:
   for p in r['context']['placements'][:6]:
    ident=p['reference_id'];y0,y1,x0,x1=p['bbox_yxyx'];core=samples[ident+'_core'];entry=dict(id=ident)
    for role in ('source','terrain'):
     a=samples[ident+'_'+role].astype(float);edge=np.zeros(a.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
     delta=E.fill_epsilon(a,edge,1e-4,factors,False).reshape(a.shape)-a
     entry[role+'_matched_window']=dict(maximum_conditioning_m=float(delta[core].max()),cells_over_1m=int(np.sum(core&(delta>1.))),cells=int(core.sum()))
    full=whole[y0:y1,x0:x1][core];entry['terrain_whole_context']=dict(maximum_conditioning_m=float(full.max()),cells_over_1m=int(np.sum(full>1.)))
    rows.append(entry)
  label,n=ndimage.label(whole>1e-3,np.ones((3,3),bool));ids=np.unique(label[analysis]);ids=ids[ids>0]
  sizes=np.bincount(label.ravel());maxima=ndimage.maximum(whole,label,ids)
  largest=sorted([dict(component=int(i),frame_cells=int(sizes[i]),maximum_conditioning_m=float(m)) for i,m in zip(ids,maxima)],key=lambda x:x['maximum_conditioning_m'],reverse=True)[:10]
  report=dict(status='DEPRESSIONS_DIAGNOSED_NOT_REPAIRED',seed_sha256=r['seed_sha256'],references=rows,
    boundary_minimum_m=float(z[~mutable].min()),analysis_minimum_m=float(z[analysis].min()),
    absolute_lowest_exit_lower_bound_m=max(0.,float(z[~mutable].min()-z[analysis].min())),
    analysis_cells_over_1m=int(np.sum(analysis&(whole>1.))),analysis_cells=int(analysis.sum()),
    largest_analysis_intersecting_depressions=largest,terrain_attempts=0,layouts=0,
    limitations=['Matched crops have censored drainage; open-edge results are diagnostics, not complete source-watershed proof.',
      'Whole-context versus matched-window values locate the scale of blockage, not its exact causal ridge.',
      'Lowest outer value is a feasibility lower bound only, not a prescribed or proven receiving path.',
      'No depression filling, channel carving or source gradient change applied.'])
  with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
