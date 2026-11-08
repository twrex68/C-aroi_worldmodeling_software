"""Read-only causal screens on preserved assembly/solution; no new solve.
REUSE CHECK: F58 assembly, saved full certificate and v3 novelty diagnostics.
Curl measures incompatibility, not a complete split of loss by cause.
"""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'detail_loss_diagnosis_20261101';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
cfg=read(ev/'all_rows_profile_20261101/profile.json');gen=Path(cfg['output'])
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed'];term=d['terminals'];receivers=d['receivers']
with np.load(gen/'terrain_75m.npz') as d:z=d['height_m']
with np.load(cfg['assembly']) as d:gx=d['east_difference_m'];gy=d['south_difference_m'];context=d['context_owner']
with np.load(Path(cfg['assembly']).parents[1]/'placement/placement.npz') as d:owner=d['node_owner']
with np.load(cfg['witness']) as d:edges=d['edges'];drops=d['drops']
with np.load(gen/'solver_state_0001.npz') as d:dual=d['multipliers']
stats=lambda a:dict(count=int(a.size),rms=float(np.sqrt(np.mean(a*a))),percentiles=dict(zip(('min','p50','p90','p99','max'),map(float,np.percentile(a,[0,50,90,99,100])))))
areas=np.bincount(owner.ravel())[1:];areas=areas[areas>0]
curl=gx[:-1]+gy[:,1:]-gx[1:]-gy[:,:-1]
quad=free[:-1,:-1]&free[:-1,1:]&free[1:,:-1]&free[1:,1:]
same=(context[:-1,:-1]==context[:-1,1:])&(context[:-1,:-1]==context[1:,:-1])&(context[:-1,:-1]==context[1:,1:])
groups={};residual_energy=0.
for name,left,right,target,actual,bed,f1,f2 in [('east',owner[:,:-1],owner[:,1:],gx,np.diff(z,axis=1),np.diff(base,axis=1),free[:,:-1],free[:,1:]),('south',owner[:-1],owner[1:],gy,np.diff(z,axis=0),np.diff(base,axis=0),free[:-1],free[1:])]:
 for category,mask in [('within_unit',(left>0)&(left==right)&f1&f2),('between_or_context',((left<=0)|(left!=right))&f1&f2),('held_interface',f1^f2)]:
  error=(actual-target)[mask];seed=(target-bed)[mask];increment=(actual-bed)[mask]
  groups[name+'_'+category]=dict(error_m=stats(error),seed_difference_m=stats(seed),output_increment_m=stats(increment),error_energy=float(np.sum(error**2)))
slack=z.ravel()[edges[:,0]]-z.ravel()[edges[:,1]]-drops
assert len(dual)==len(slack)
binding=slack<1e-5
q=read(cfg['qualification']);h,w=z.shape;geom=G.sheet_geom('lp',frame=q['frame']);metric={k:v.astype(np.float32) for k,v in geom.geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float)).items()}
fixed_sources=np.flatnonzero(valid.ravel()&~free.ravel()&(receivers.ravel()>=0));fixed_sources=fixed_sources[free.ravel()[receivers.ravel()[fixed_sources]]]
requirements=[];zf=z.ravel();bf=base.ravel();tf=term.ravel()
for p in fixed_sources:
 y,x=divmod(int(p),w);r=int(receivers.ravel()[p]);ry,rx=divmod(r,w)
 def distance(dy,dx):return 1000*float(np.hypot(dy*metric['gyy'][y,x]+dx*metric['gyx'][y,x],dy*metric['gxy'][y,x]+dx*metric['gxx'][y,x]))
 length=distance(ry-y,rx-x);required=0.;competitor=-1
 for dy in (-1,0,1):
  for dx in (-1,0,1):
   yy,xx=y+dy,x+dx
   if not(dy or dx) or not(0<=yy<h and 0<=xx<w) or not valid[yy,xx]:continue
   n=yy*w+xx
   if tf[n]==tf[p] or bf[p]<=bf[n]:continue
   assert not free[yy,xx]
   demand=(bf[p]-bf[n])*length/distance(dy,dx)
   if demand>required:required=demand;competitor=n
 if competitor>=0:requirements.append(dict(p=int(p),receiver=r,competitor=competitor,required_drop_m=float(required),actual_drop_m=float(zf[p]-zf[r]),shortfall_m=float(max(0,required-(zf[p]-zf[r])))))
receipt=dict(status='DETAIL_LOSS_AND_INTERFACE_DIAGNOSIS_NOT_ACCEPTANCE',terrain_sha256=read(gen/'report.json')['payload_sha256'],unit_area_cells=stats(areas.astype(float)),unit_equivalent_square_width_m=stats(np.sqrt(areas)*75),source_gradient_curl_m=dict(within_context=stats(curl[quad&same]),across_context=stats(curl[quad&~same])),gradient_groups=groups,binding_constraints=int(binding.sum()),constraints=int(len(slack)),binding_dual_sum=float(dual[binding].sum()),all_dual_sum=float(dual.sum()),binding_slack_threshold_m=1e-5,fixed_to_editable_count=len(fixed_sources),competing_terminal_interfaces=len(requirements),violated_dominance_count=sum(r['shortfall_m']>1e-7 for r in requirements),maximum_interface_shortfall_m=max(r['shortfall_m'] for r in requirements),requirements=requirements,seconds=time.perf_counter()-start,limitations=['No counterfactual solve: integrability and drainage contributions are not numerically separated.','Small units and nonzero gradient circulation identify assembly pressure, not a prescribed remedy or acceptable detail threshold.'])
with (out/'READBACK.json').open('x',encoding='utf-8') as s:json.dump(receipt,s,indent=2);s.flush();os.fsync(s.fileno())
print(json.dumps({k:v for k,v in receipt.items() if k not in ('requirements','gradient_groups')}),flush=True)
