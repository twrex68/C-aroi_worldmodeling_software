"""Attribute saved pit creation without recomputing the physical step.
Reuse E7 conditional-incision and min-donor deposition invariants, E4 face-flux
formula, existing saved readback and inspector39. No new candidate or fitting.
"""
import os,json,hashlib,contextlib,subprocess,sys
from pathlib import Path
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';rf=root/'v3_new_world/modeling/intermediates/rf1';out=ev/'holistic_physical_diagnosis_20261103';work=ev/'_w_hpdiag_20261103';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
import numpy as np
from numba import njit
import cearoi_erosion_v7 as E
import cearoi_s12_sheet_geom_v3 as G
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  src=ev/'holistic_physical_readback_20261103';r=read(src/'READBACK.json')
  with np.load(rf/'hp25_20261103_r2/step_001.npz') as d:z=d['height_m'];analysis=d['analysis']
  with np.load(ev/'holistic_fine_grade_fit_20261103_r7/diagnostic_surface.npz') as d:before=d['height_m']
  with np.load(src/'routing.npz') as d:pits=d['analysis_pits'];term=d['raw_terminals'];lift=d['conditioning_lift_m']
  ar=read(ev/'holistic_alignment_20261102/READBACK.json');h,w=z.shape;g=G.sheet_geom('lp',frame=ar['frame']).geom_grid(np.arange(h),np.arange(w));args=[np.ascontiguousarray(g[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')]
  seed=np.zeros(z.shape,bool);seed[tuple(ar['anchor_yx'])]=True;myy,mxy,myx,mxx=[float(a.mean()) for a in args];fac=np.array([np.hypot(dy*myy+dx*myx,dy*mxy+dx*mxx)/np.hypot(myy,mxy) for dy,dx in zip(E.D8_DY,E.D8_DX)])
  zf=njit(cache=False)(E.fill_epsilon.py_func)(before,seed,1e-4,fac,False);rec=njit(cache=False)(E.dinf_receivers.py_func)(zf,seed.ravel(),*args,h,w,False,E._F_CDY,E._F_CDX,E._F_DDY,E._F_DDX)
  good=np.zeros(z.size,bool)
  for rr,ww in ((rec[0],rec[2]),(rec[1],rec[3])):good|=(rr>=0)&(ww>0)&(before.ravel()>before.ravel()[np.maximum(rr,0)])
  ids=np.flatnonzero(pits.ravel());rates=[]
  for c in ids:
   y,x=divmod(int(c),w);rate=0.
   for dy,dx in ((-1,0),(1,0),(0,-1),(0,1)):
    q=(y+dy)*w+x+dx
    L=(E._step_len_m.py_func(*args,c,dy,dx)+E._step_len_m.py_func(*args,q,dy,dx))*.5
    fy,fx=(0,1) if dy else (1,0);face=(E._step_len_m.py_func(*args,c,fy,fx)+E._step_len_m.py_func(*args,q,fy,fx))*.5
    slope=np.clip((before.ravel()[c]-before.ravel()[q])/L,-.9,.9);flow=.002*slope/(1-slope*slope)
    rate-=flow*face/(g['area_km2'].ravel()[c]*1e6)
   rates.append(rate)
  rates=np.array(rates);inside=analysis.ravel()[term[analysis]]
  bands=[b for q in r['comparisons'] for b in q['bands']];record=dict(status='SAVED_STEP_CAUSAL_DIAGNOSIS_NO_RECOMPUTE',analysis_pits=len(ids),pits_with_strict_actual_initial_receiver=int(np.sum(good[ids])),initial_diffusion_tendency_upward_pits=int(np.sum(rates>0)),pit_net_rise_cells=int(np.sum((z-before)[pits]>0)),pit_initial_diffusion_rate_m_per_year_percentiles=np.percentile(rates,[0,50,100]).tolist(),analysis_d8_ending_in_internal_pits=int(inside.sum()),analysis_d8_ending_at_context_pits=int((~inside).sum()),band_retention_range=[min(b['after_to_before'] for b in bands),max(b['after_to_before'] for b in bands)],explanation=['For a node with a strict actual downhill positive receiver, the implicit weighted average leaves at least one receiver below it; receiver-first order prevents later incision into an uphill dependency.','Sediment runs donor-first and limits every receiving deposit by the smallest updated donor minus1mm; that preserves at least one downhill link for those nodes.','E7 diffusion is the final height operation here, with no clipping/denudation. New pits with that initial strict-edge property therefore arise in the diffusion stage. Initial face-flux tendencies and saved net rises are independent supporting evidence, not a replay.','The full20,000-year erosion/deposition update precedes all65hillslope-diffusion substeps. Those substeps enforce diffusion stability, not channel clearance or simultaneous river export.','This behavior is not a pilot frame inflow defect: initial one-step context proof passed and no outside inflow now feeds analysis. It is a real process-order/final-drainage issue that also needs handling in production.'],recommended_next='Keep accepted preparation and saved physical checkpoint. Qualify existing drainage-integrity closure on the saved bed with fine-scale local changes and source-fidelity checks; do not repeat seed fitting or restart physical erosion. Distinguish process-time ponding from final displayed drainage; no unapproved basin invented.',remaining='New physical-field detail review before dependent shaping. Full regional receiving terrain and final novelty remain open. More erosion attempts are not authorized.',physical_steps_recomputed=0)
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
  assert read(ev/'repair25_approved_cycle_20261101.json')['layout_baseline']+read(ev/'repair25_approved_cycle_20261101.json')['new_layouts']<61
  subprocess.run([sys.executable,'-B','_s12_patchers/make_earth_source_inspection_v39.py'],check=True,stdout=log,stderr=log)
  subprocess.run([sys.executable,'-B','-m','_scratch.earth_source_inspection_20261031_v39','--physical-step',str(src),'--out',str(out/'visual')],check=True,stdout=log,stderr=log)
  print(json.dumps(record),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
