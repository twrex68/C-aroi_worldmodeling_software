"""Qualify actual dense source placement plus fixed-interface feasibility.
REUSE CHECK: F61 planner/assembly, F59 forest-required-drop proof, F58 full QP,
S19 saved-array routing. Six fixed windows are conditional local diagnostics;
their boundary values come from the full feasible witness, not author terrain.
No window is claimed to be a complete production catchment or final pilot.
"""
import os,json,hashlib,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v68 as F
import l3_source_support_v19 as S
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'gradient_contact_fit_qualification_20261101';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
cfg=read(ev/'all_rows_profile_20261101/profile.json');src=ev/'target_gradient_contacts_20261101';plan=read(src/'placement/PLACEMENT.json');assert plan['complete_anchor_scan']
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed'];baseline_receiver=d['receivers']
with np.load(src/'placement/placement.npz') as d:receiver=d['prescribed_target_receivers'];owner=d['node_owner'];chosen=d['chosen_templates']
with np.load(src/'assembly/source_context.npz') as d:gx=d['east_difference_m'];gy=d['south_difference_m'];proposal=base+d['source_texture_m'];context=d['context_owner']
from scipy import ndimage
with np.load(cfg['guard']) as d:terminals=d['terminals']
q=read(cfg['qualification']);h,w=base.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric=geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
# The transported per-unit height offsets are not a coherent surface.
# Integrate the existing physical gradients before deriving any free routing;
# the exact original fixed terrain remains the boundary for this projection.
lat,_=geom.latlon(np.arange(h,dtype=float),np.zeros(h));dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg']
wx=np.broadcast_to((dy/dx)[:,None],gx.shape);wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],gy.shape)
proposal,projection=F.join_earth_gradients(base,valid,~free,gx,gy,wx,wy)
assert np.array_equal(proposal[~free],base[~free],equal_nan=True)
with (out/'scalar_projection.npz').open('xb') as f:np.savez_compressed(f,proposal=proposal);f.flush();os.fsync(f.fileno())
with (out/'PROJECTION.json').open('x',encoding='utf-8') as f:json.dump(projection,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(stage='scalar_projection_saved',seconds=time.perf_counter()-start)),flush=True)
terminal=np.unique(terminals[free]);assert len(terminal)==1
route_witness,route_edges,route_drops,route_proof=F.source_guided_drainage_witness(base,proposal,valid,free,dict(receivers=baseline_receiver,terminals=terminals),int(terminal[0]),metric,routing_method='basin_spill')
receiver=baseline_receiver.copy();receiver.ravel()[route_edges[:,0]]=route_edges[:,1]
assert np.array_equal(receiver[~free],baseline_receiver[~free])
ends=np.arange(receiver.size);linked=receiver.ravel()>=0;ends[linked]=receiver.ravel()[linked]
for _ in range(receiver.size.bit_length()+1):ends=ends[ends]
assert np.array_equal(ends[valid.ravel()],terminals.ravel()[valid.ravel()])
with (out/'routing_witness.npz').open('xb') as f:np.savez_compressed(f,receivers=receiver);f.flush();os.fsync(f.fileno())
with np.load(src/'placement/reference_influence.npz') as d:influence=d['reference_influence']
clearance=ndimage.distance_transform_edt(free);anchors=[]
for bi in range(6):
 distance=ndimage.distance_transform_edt(influence==bi);allowed_centres=(influence==bi)&(clearance>=52.)
 assert allowed_centres.any();score=np.where(allowed_centres,distance,-1.);index=int(np.argmax(score));y,x=divmod(index,w);anchors.append(dict(yx=[y,x],bank_index=bi,reference_context_clearance_cells=float(distance[y,x]),domain_clearance_cells=float(clearance[y,x])))
with (out/'ANCHORS.json').open('x',encoding='utf-8') as f:json.dump(dict(selection='Before fitting: deepest supported interior of each reference influence, constrained to full fixed-window domain support; no output-height/quality selection.',anchors=anchors),f,indent=2);f.flush();os.fsync(f.fileno())
required=np.zeros(base.shape);diagnosis=read(ev/'detail_loss_diagnosis_20261101/READBACK.json');tol=1e-7
for item in diagnosis['requirements']:
 p=item['p'];assert receiver.ravel()[p]==item['receiver'];required.ravel()[p]=item['required_drop_m']+4*tol
witness,edges,drops,proof=F.prescribed_forest_witness(base,proposal,valid,free,receiver,minimum_edge_drop_m=required)
assert witness is not None and np.array_equal(witness[~free],base[~free],equal_nan=True)
assert np.all(witness[free]>=1.)
with (out/'witness.npz').open('xb') as f:np.savez_compressed(f,witness=witness,edges=edges,drops=drops);f.flush();os.fsync(f.fileno())
q=read(cfg['qualification']);h,w=base.shape;geom=G.sheet_geom('lp',frame=q['frame']);anchors=read(out/'ANCHORS.json')['anchors'];refs=read(ev/'branch_profile_20261101/composition/SOURCE_BINDINGS.json')['references']
bank_of_unit=np.r_[-1,[plan['templates'][int(t)]['bank_index'] for t in chosen]];totals=np.zeros((6,4));records=[];arrays={}
ep,eq=edges.T;py,px=np.divmod(ep,w);qy,qx=np.divmod(eq,w)
for k,anchor in enumerate(anchors):
 y,x=anchor['yx'];y0,y1=y-50,y+51;x0,x1=x-50,x+51;sl=np.s_[y0:y1,x0:x1];v=valid[sl].copy();f=free[sl].copy();f[[0,-1],:]=False;f[:,[0,-1]]=False
 b=base[sl].copy();b[~f]=witness[sl][~f];zproof=witness[sl].copy()
 take=(py>=y0)&(py<y1)&(px>=x0)&(px<x1)&(qy>=y0)&(qy<y1)&(qx>=x0)&(qx<x1)
 e=np.column_stack(((py[take]-y0)*101+px[take]-x0,(qy[take]-y0)*101+qx[take]-x0));d=drops[take];active=f.ravel()[e[:,0]]|f.ravel()[e[:,1]];e=e[active];d=d[active]
 lat,_=geom.latlon(np.arange(y0,y1,dtype=float),np.zeros(101));dy=1000*M.KM_PER_DEG*q['frame']['dlat_deg'];dx=1000*M.ew_km_per_deg(lat)*q['frame']['dlon_deg']
 ex=gx[y0:y1,x0:x1-1];ey=gy[y0:y1-1,x0:x1];wx=np.broadcast_to((dy/dx)[:,None],ex.shape);wy=np.broadcast_to(((dx[:-1]+dx[1:])/(2*dy))[:,None],ey.shape)
 z,fit=F.join_earth_gradients(b,v,~f,ex,ey,wx,wy,drainage_edges=e,minimum_drop_m=d,drainage_witness_m=zproof,constraint_tol_m=min(1e-7,float(d.min())/4),constraint_quadratic_solver='clarabel',constraint_generation=True,constraint_all_rows=True,constraint_solver_time_limit_s=20.)
 assert np.array_equal(z[~f],b[~f],equal_nan=True) and np.all(z.ravel()[e[:,0]]>z.ravel()[e[:,1]])
 localmetric=geom.geom_grid(np.arange(y0,y1,dtype=float),np.arange(x0,x1,dtype=float));raw=S.raw_drainage_transfer(z,v,localmetric);assert not np.any(f&(raw['receivers']<0))
 core=np.zeros(f.shape,bool);core[16:-16,16:-16]=True;o=owner[sl];bed=base[sl]
 for left,right,seed,actual,beddiff,mask in ((o[:,:-1],o[:,1:],ex,np.diff(z,axis=1),np.diff(bed,axis=1),core[:,:-1]&core[:,1:]),(o[:-1],o[1:],ey,np.diff(z,axis=0),np.diff(bed,axis=0),core[:-1]&core[1:])):
  mask=mask&(left>0)&(left==right);banks=bank_of_unit[left[mask]];seed=(seed-beddiff)[mask];actual=(actual-beddiff)[mask]
  for bi in range(6):
   selected=banks==bi;totals[bi]+=np.array([selected.sum(),np.sum(seed[selected]**2),np.sum(actual[selected]**2),np.sum((seed[selected]-actual[selected])**2)])
 arrays.update({f'window_{k}_'+name:value for name,value in dict(fitted=z,base=b,witness=zproof,free=f,valid=v,edges=e,drops=d,owner=o,source_gx=ex,source_gy=ey).items()})
 records.append(dict(anchor_yx=[y,x],bounds_yxyx=[y0,y1,x0,x1],fit=fit,held_exact=True,no_interior_raw_terminals=True,scope='Actual placed source field with boundary heights from global feasibility witness; conditional method test, not production catchment or final routing acceptance.'))
 print(json.dumps(dict(window=k,status='LOCAL_FIT_PASS',seconds=time.perf_counter()-start)),flush=True)
metrics=[]
for ref,(n,ss,tt,ee) in zip(refs,totals):
 assert n>0;metrics.append(dict(id=ref['id'],within_unit_edges=int(n),source_difference_rms_m=float(np.sqrt(ss/n)),output_increment_rms_m=float(np.sqrt(tt/n)),retained_rms_ratio=float(np.sqrt(tt/ss)),error_rms_m=float(np.sqrt(ee/n))))
with (out/'windows.npz').open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
areas=np.bincount(owner.ravel())[1:];curl=gx[:-1]+gy[:,1:]-gx[1:]-gy[:,:-1];quad=free[:-1,:-1]&free[:-1,1:]&free[1:,:-1]&free[1:,1:];same=(context[:-1,:-1]==context[:-1,1:])&(context[:-1,:-1]==context[1:,:-1])&(context[:-1,:-1]==context[1:,1:])
result=dict(status='ACTUAL_PLACEMENT_CONDITIONAL_FIT_NOT_PILOT',forest=proof,source_routing=route_proof,all_terminal_ids_exact=True,all_held_receivers_exact=True,windows=records,source_gradient_comparisons=metrics,unit_cell_percentiles=np.percentile(areas,[0,50,90,99,100]).tolist(),context_crossing_squares=int(np.sum(quad&~same)),curl_rms_m=float(np.sqrt(np.mean(curl[quad&~same]**2))),payload_sha256=sha(out/'windows.npz'),witness_sha256=sha(out/'witness.npz'),producer_sha256=sha(F.__file__),placement_sha256=sha(src/'placement/placement.npz'),seconds=time.perf_counter()-start,terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(dict(metrics=metrics,unit_cell_percentiles=result['unit_cell_percentiles'],seconds=result['seconds'])),flush=True)
