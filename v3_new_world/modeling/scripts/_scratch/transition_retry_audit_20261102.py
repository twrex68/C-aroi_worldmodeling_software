"""Read-only final audit of saved 25m candidate; no acceptance promotion.
REUSE CHECK: S21 raw metric receivers, existing pointer-walk independent check,
inspector24 fixed comparison footprints and inspector22 rotation-pair audit.
Exact/affine-copy tests are diagnostic, not proof of original-looking geography.
"""
import os,json,hashlib,contextlib,itertools
from pathlib import Path
import numpy as np
import l3_source_support_v21 as S
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';gen=root/'v3_new_world/modeling/intermediates/rf1/lp_rolling_gis_25m_20261102_transition2'
out=ev/'transition_retry_audit_20261102';work=ev/'_w_transition_retry_audit_20261102';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text());sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  cfg=read(ev/'transition_retry_profile_20261102/profile.json');report=read(gen/'report.json');comparison=read(gen/'comparison/READBACK.json');provenance=read(gen/'PROVENANCE.json')
  assert sha(gen/'terrain_25m.npz')==report['payload_sha256']==comparison['payload_sha256'];assert comparison['engineering_pass']
  for p,h in cfg['inputs'].items():assert sha(p)==h
  with np.load(gen/'terrain_25m.npz') as d:z=d['height_m'];valid=d['valid'];free=d['editable'];assert z.dtype==np.float64
  with np.load(cfg['source']) as d:base=d['baseline_m'];assert np.array_equal(z[~free],base[~free]);assert np.all(z[free]>=d['minimum_m'][free])
  with np.load(cfg['guard']) as d:expected=d['terminals'];assert np.array_equal(free,d['allowed'])
  q=read(cfg['qualification']);h,w=z.shape;g=G.sheet_geom('lp',frame=q['frame']);metric=g.geom_grid(np.arange(h),np.arange(w));raw=S.raw_drainage_transfer(z,valid,metric);receiver=raw['receivers'].ravel()
  ids=np.flatnonzero(valid.ravel()&(receiver>=0));dest=receiver[ids]
  assert np.all(z.ravel()[ids]>z.ravel()[dest]);assert np.all(np.maximum(abs(ids//w-dest//w),abs(ids%w-dest%w))==1)
  end=np.arange(z.size,dtype=np.int64);end[ids]=dest
  for iterations in range(z.size.bit_length()+1):
   step=end[end]
   if np.array_equal(step,end):break
   end=step
  else:raise ValueError('Independent terminal walk did not resolve')
  assert np.array_equal(end.reshape(z.shape)[valid],expected[valid]);assert np.array_equal(end.reshape(z.shape)[valid],raw['terminals'][valid])
  copies=[]
  with np.load(gen/'comparison/comparison_samples.npz') as d:
   for r in comparison['comparisons']:
    ident=r['id'];earth=d[ident+'_source'];target=d[ident+'_terrain'];core=d[ident+'_core'];yy,xx=np.indices(core.shape);v=(target-earth)[core];design=np.column_stack((np.ones(core.sum()),xx[core],yy[core]));coef=np.linalg.lstsq(design,v,rcond=None)[0];residual=v-design@coef
    copies.append(dict(id=ident,compared_owned_cells=int(core.sum()),exact_height_equal=bool(np.array_equal(target[core],earth[core])),datum_only_residual_rms_m=float(np.std(v)),datum_plus_plane_residual_rms_m=float(np.sqrt(np.mean(residual**2))),limitation='Nonzero residual rules out exact numeric/plane-offset equality only; preserved source forms can still resemble Earth.'))
  with np.load(cfg['assembly']) as d:owner=d['context_owner']
  plan=read(cfg['context_record']);
  with np.load(ev/'fine_nested_source_20261101/fine_source_support.npz') as d:regional=d['baseline_m']
  increment=z-regional;pairs=[]
  for left,right in itertools.combinations(plan['placements'],2):
   y0,y1,x0,x1=left['bbox_yxyx'];a=increment[y0:y1,x0:x1];am=owner[y0:y1,x0:x1]==left['unit_id'];y0,y1,x0,x1=right['bbox_yxyx'];b=increment[y0:y1,x0:x1];bm=owner[y0:y1,x0:x1]==right['unit_id'];best=None
   for turn in range(4):
    mask=am&np.rot90(bm,turn)
    if mask.sum()<1000:continue
    av=a[mask];bv=np.rot90(b,turn)[mask];av=av-av.mean();bv=bv-bv.mean();den=np.sqrt(np.sum(av*av)*np.sum(bv*bv))
    if den==0:continue
    rec=dict(first=left['unit_id'],second=right['unit_id'],references=[left['reference_id'],right['reference_id']],quarter_turn=turn,common_cells=int(mask.sum()),correlation=float(np.sum(av*bv)/den),datum_removed_difference_rms_m=float(np.sqrt(np.mean((av-bv)**2))))
    if best is None or rec['correlation']>best['correlation']:best=rec
   if best:pairs.append(best)
  with np.load(ev/'transition_projection_20261102/projection.npz') as d:change=z[free]-d['proposal'][free]
  bands=[b['terrain_std_ratio'] for r in comparison['comparisons'] for b in r['bands'] if b['supported_cells']]
  result=dict(status='SAVED_25M_PILOT_AUDIT_ENGINEERING_PASS_VISUAL_PENDING',terrain_sha256=report['payload_sha256'],readback_sha256=sha(gen/'comparison/READBACK.json'),provenance_sha256=sha(gen/'PROVENANCE.json'),full_frame_valid_cells=int(valid.sum()),editable_cells=int(free.sum()),independent_terminal_changes=0,terminal_ids=np.unique(expected[free]).tolist(),independent_pointer_iterations=iterations,strict_raw_descent=True,held_values_exact=True,accepted_cores_exact=comparison['checks']['accepted_cores_exact'],land_floor_pass=True,retained_dtype=str(z.dtype),physical_spacing_km=q['cardinal_step_km_min_max'],drainage_fit_change_m=dict(rms=float(np.sqrt(np.mean(change**2))),min=float(change.min()),max=float(change.max())),supported_band_ratio_range=[min(bands),max(bands)],exact_copy_diagnostics=copies,rotation_aligned_pairs=pairs,largest_pair_correlations=sorted(pairs,key=lambda p:p['correlation'],reverse=True)[:8],final_visual_acceptance=False,final_join_acceptance=False,final_novelty_acceptance=False,layouts=0,terrain_attempts=0,limitations=['1000-cell pair support is the existing display diagnostic minimum, not a novelty threshold.','Cross-region source use is disclosed in the frozen usage ledger; this test covers within-pilot patterns.','The coarse pilot boundary remains unfinished regional terrain; no rollout or downstream release.'])
  with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print(json.dumps({k:v for k,v in result.items() if k not in ('rotation_aligned_pairs','largest_pair_correlations','exact_copy_diagnostics')}),flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise

