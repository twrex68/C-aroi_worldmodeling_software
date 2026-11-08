"""Qualify complete-landform capacity after author-approved water exclusions.
REUSE CHECK: S27 complete upstream inventory and F104 exact source windows;
frozen routing-only arrays and original native heights. No reseeding, erosion,
water filling, source height edits or new reference/terrain acceptance.
"""
from pathlib import Path
import os,json,hashlib,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_dryland_capacity_20261106';work=ev/'_w_sdc_20261106';out.mkdir();work.mkdir();os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,j):
 with (out/n).open('x') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 import numpy as np
 from scipy import ndimage
 import l3_source_support_v27 as S
 import l3_plains_stage_v107 as F
 ledger=read(ev/'repair25_approved_cycle_20261101.json');approval=ledger['production_receiving_plan']['variety_repair']['water_surface_review'];assert approval['approved']
 water=ev/'source_water_inventory_20261106/water_overlap.npz';assert sha(water)==approval['mask_sha256']
 routes=read(ev/'source_route_inventory_20261106/READBACK.json');rows=[]
 with np.load(water) as wm:
  for r in routes['references']:
   ident=r['id'];rr=read(r['report']);inv=read(rr['original_inventory']);assert sha(inv['grid'])==inv['grid_sha256'] and sha(rr['routing_payload'])==rr['routing_payload_sha256']
   if ident+'_mapped_water' not in wm.files:
    rows.append(dict(id=ident,status='NOT_SCREENED_BY_US_WATER_INVENTORY',prior_complete_context_count=len(rr['whole_contexts'])));continue
   with np.load(inv['grid']) as f:z=f['height_m']
   with np.load(inv['binding']) as f:author=f['eligible']
   with np.load(rr['routing_payload']) as f:routing=f['routing_height_m'];oldlabels=f['labels']
   bad=wm[ident+'_mapped_water'];bank=F._earth_terrain_source_banks([dict(height_m=z,eligible=author,nonterrain_surface_mask=bad)])[0];eligible=bank['eligible'];metric={k:np.full(z.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()}
   labels,graph,features=S.complete_source_features(routing,np.ones(z.shape,bool),eligible,metric,np.full(z.shape,.025**2),.09)
   counts=np.bincount(oldlabels[bad&author].ravel().clip(0));old_clean=[]
   for c in rr['whole_contexts']:
    lab=c['label'];a,b,cx,d=c['bbox_yxyx']
    if (lab>=len(counts) or counts[lab]==0) and eligible[a:b,cx:d].all():old_clean.append(c)
   contexts=[]
   for feat in features['features']:
    a,b,c,d=feat['bbox_yxyx'];ry,rx=feat['receiver_yx'];a,b,c,d=min(a,ry)-48,max(b,ry+1)+48,min(c,rx)-48,max(d,rx+1)+48
    if min(a,c)<0 or b>z.shape[0] or d>z.shape[1] or not eligible[a:b,c:d].all():continue
    contexts.append(dict(label=feat['label'],branch_area_km2=feat['area_km2'],context_area_km2=(b-a)*(d-c)*.000625,bbox_yxyx=[a,b,c,d]))
   contexts.sort(key=lambda t:-t['branch_area_km2']);windows=F._earth_eligible_source_windows(eligible,z.shape,(240,240))
   # Connected dry-land topology does not certify complete geomorphic units.
   cl,n=ndimage.label(eligible,np.ones((3,3),bool));sizes=np.bincount(cl.ravel());sizes[0]=0
   p=out/(ident+'_inventory.npz')
   with p.open('xb') as f:np.savez_compressed(f,eligible=eligible,labels=labels,receivers=graph['receivers']);f.flush();os.fsync(f.fileno())
   result=dict(id=ident,status='CAPACITY_DIAGNOSTIC_NOT_SOURCE_SELECTION',author_eligible_cells=int(author.sum()),dryland_cells=int(eligible.sum()),dryland_component_count=int(n),largest_dryland_component_cells=int(sizes.max()),prior_complete_context_count=len(rr['whole_contexts']),prior_contexts_still_clear=len(old_clean),prior_largest=rr['whole_contexts'][:1],recomputed_feature_count=len(features['features']),water_free_complete_contexts=len(contexts),largest_water_free_contexts=contexts[:10],water_free_6km_square_count=int(windows.sum()),inventory=str(p),inventory_sha256=sha(p),original_source_unchanged=sha(inv['grid'])==inv['grid_sha256'])
   save(ident+'_READBACK.json',result);rows.append(result);print(json.dumps(result),flush=True)
 # Correct the earlier ablation count label from an actual fresh raw graph.
 fit=ev/'source_context_release_20261106';receipt=read(fit/'READBACK.json');assert sha(fit/'fitted.npz')==receipt['payload_sha256']
 with np.load(fit/'fitted.npz') as f:zz=f['height_m'];valid=f['valid']
 with np.load(ev/'source_context_repair_20261106/source_field.npz') as f:terminal=int(f['terminal'])
 metric={k:np.full(zz.shape,v,np.float32) for k,v in dict(gyy=.025,gxy=0.,gyx=0.,gxx=.025).items()};raw=S.raw_drainage_transfer(zz,valid,metric);rr=raw['receivers'];root_is_terminal=bool(valid.ravel()[terminal] and rr.ravel()[terminal]<0);count=int(np.sum(valid&(rr<0)))
 save('ABLATION_COUNT_CORRECTION.json',dict(original_receipt=str(ev/'source_context_release_readback_20261106/READBACK.json'),original_preserved=True,raw_terminal_cells=count,intended_anchor_is_terminal=root_is_terminal,raw_nonanchor_terminal_cells=count-int(root_is_terminal),raw_interior_terminal_cells=int(np.sum(valid&~raw['edge']&(rr<0))),original_report_assumed_terminal_anchor_incorrectly=True))
 save('READBACK.json',dict(status='APPROVED_WATER_EXCLUSIONS_CAPACITY_DIAGNOSED',references=rows,author_approval=approval,original_heights_unchanged=True,physical_steps=0,terrain_attempts=0,layouts=0,limitations=['Routing-only conditioning was reused as organization, never as terrain height.','Water-free rectangles and pixel connectivity are implementation diagnostics, not complete natural banks or imagery certification.','No tiny-feature fallback, source reselection or new terrain has been adopted.']))
