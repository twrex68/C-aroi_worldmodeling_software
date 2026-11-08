"""Read-only sub-metre depression comparison using six approved GIS banks.
REUSE CHECK: accepted source-context r2 arrays/masks, E4 fill at ZERO epsilon,
and existing physical checkpoint. No terrain filling, new extraction footprint,
water classification, rainfall simulation or acceptance threshold is adopted.
"""
import os,json,hashlib,contextlib
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';out=ev/'holistic_microdepression_compare_20261103';work=ev/'_w_hpmicro_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from scipy import ndimage
from numba import njit
import cearoi_erosion_v7 as E
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
fill=njit(cache=False)(E.fill_epsilon.py_func)
def measure(z,eligible,seeds):
 filled=fill(z,seeds,0.,np.hypot(E.D8_DY,E.D8_DX),False).reshape(z.shape);depth=filled-z;depressed=depth>0.;lab,n=ndimage.label(depressed,np.ones((3,3),bool));ids=np.arange(1,n+1)
 if n:
  # A component crossing the eligible mask is censored, not silently complete.
  complete=ndimage.minimum(eligible.astype(np.uint8),lab,ids)>0;keep=ids[complete];maximum=np.asarray(ndimage.maximum(depth,lab,ids))[complete];area=np.asarray(ndimage.sum(np.ones(z.shape),lab,ids))[complete]*625.
 else:keep=np.array([],int);maximum=area=np.array([])
 return dict(eligible_cells=int(eligible.sum()),eligible_area_km2=float(eligible.sum()*.000625),eligible_depressed_cells=int(np.sum(depressed&eligible)),eligible_max_depth_m=float(depth[eligible].max()),complete_depression_components=len(keep),component_max_depth_percentiles_m=np.percentile(maximum,[0,50,95,100]).tolist() if len(keep) else [],components_max_depth_at_most_pilot_max=int(np.sum(maximum<=.313756)),component_area_percentiles_m2=np.percentile(area,[0,50,95,100]).tolist() if len(keep) else [],component_volume_m3=float(np.sum(depth[np.isin(lab,keep)])*625.) if len(keep) else 0.)
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'source_extent_proposal_20261101_r2/source_context.npz';assert sha(src)=='27ea3ead1c00088bc039969b9bd533ddda6c38f7c75d86b92204771c90a7cb80'
  refs=read(ev/'holistic_seed_20261102/CONTEXT.json')['placements'][:6];rows=[]
  with np.load(src) as d:
   for ref in refs:
    key=ref['reference_id'];z=d[key+'_height_m'];eligible=d[key+'_proposed'];seeds=~eligible;seeds[[0,-1]]=True;seeds[:,[0,-1]]=True;valid=np.isfinite(z);assert valid.all()
    rows.append(dict(id=key,**measure(z,eligible,seeds)))
  with np.load(rf/'hp25_20261103_r2/step_001.npz') as d:z=d['height_m'];analysis=d['analysis']
  seeds=np.zeros(z.shape,bool);seeds[tuple(read(ev/'holistic_alignment_20261102/READBACK.json')['anchor_yx'])]=True
  target=measure(z,analysis,seeds)
  report=dict(status='MICRODEPRESSION_COMPARISON_NOT_POND_ACCEPTANCE',source_sha256=sha(src),references=rows,pilot=target,method='Priority-flood spill elevations with zero epsilon; no synthetic grade contribution. Complete eight-connected positive-depth components only; crop-crossing components censored.',limitations=['GIS depressions mix real terrain, structures, land cover, interpolation and errors; these measurements do not classify them as natural ponds.','The pilot depressions are newly created by model diffusion; source overlap does not prove that process or geography is correct.','No runoff/infiltration/evaporation or water surface was solved. A strict dry-bed graph failure is not itself a quantified hydraulic obstruction.','No numeric tolerance or frozen terrain gate changed; no candidate or water feature adopted.'],primary_sources=[dict(url='https://www.usgs.gov/ngp-standards-and-specifications/elevation-derived-hydrography-data-acquisition-specifications-15',finding='Distinguishes hydroconditioned surfaces, true sinks, monotonic network enforcement and minimal alteration; do not apply its lidar numeric thresholds blindly to25m samples.'),dict(url='https://esurf.copernicus.org/articles/9/105/2021/',finding='Fill-Spill-Merge models water storage/overflow separately from eliminating terrain depressions; sufficient water and connectivity are required, not presumed.'),dict(url='https://www.usgs.gov/publications/assessment-and-validation-depressions-digital-elevation-models-multiple-elevation-data',finding='USGS notes difficulty separating artificial and real DEM depressions; field/source validation needed.')],layouts=0,terrain_attempts=0)
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
  print(json.dumps(report),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
