"""Check the existing source-guided routing against the actual fixed domain.
REUSE CHECK: F65 source_guided_drainage_witness/basin-spill path, S19 guard,
complete F61 source placement. No new routing algorithm or terrain output.
"""
import os,json,time,hashlib
from pathlib import Path
import numpy as np
import l3_plains_stage_v65 as F
import cearoi_s12_sheet_geom_v3 as G
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'source_route_capacity_20261101';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'));cfg=read(ev/'all_rows_profile_20261101/profile.json')
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid'];protected=d['source_protected']
with np.load(cfg['guard']) as d:free=d['allowed'];baseline={k:d[k] for k in ('receivers','terminals')}
with np.load(ev/'target_group_scales_20261101/assembly/source_context.npz') as d:proposal=base+d['source_texture_m']
terminal=np.unique(baseline['terminals'][free]);assert len(terminal)==1
q=read(cfg['qualification']);h,w=base.shape;metric=G.sheet_geom('lp',frame=q['frame']).geom_grid(np.arange(h,dtype=float),np.arange(w,dtype=float))
try:
 witness,edges,drops,proof=F.source_guided_drainage_witness(base,proposal,valid,free,baseline,int(terminal[0]),metric,routing_method='basin_spill')
 r=baseline['receivers'].copy();r.ravel()[edges[:,0]]=edges[:,1]
 assert np.array_equal(r[~free],baseline['receivers'][~free]) and np.array_equal(witness[~free],base[~free],equal_nan=True)
 ends=np.arange(r.size);linked=r.ravel()>=0;ends[linked]=r.ravel()[linked]
 for _ in range(r.size.bit_length()+1):ends=ends[ends]
 assert np.array_equal(ends[valid.ravel()],baseline['terminals'].ravel()[valid.ravel()])
 with (out/'routing_witness.npz').open('xb') as f:np.savez_compressed(f,witness=witness,receivers=r,edges=edges,drops=drops);f.flush();os.fsync(f.fileno())
 result=dict(status='EXISTING_SOURCE_ROUTE_FEASIBLE_NOT_TERRAIN',proof=proof,all_terminal_ids_exact=True,all_held_receivers_exact=True,all_held_heights_exact=True,proposal_percentiles_m=np.percentile(proposal[free],[0,5,50,95,100]).tolist(),payload_sha256=hashlib.sha256((out/'routing_witness.npz').read_bytes()).hexdigest())
except ValueError as error:result=dict(status='EXISTING_SOURCE_ROUTE_REJECTED',error=str(error))
result.update(seconds=time.perf_counter()-start,terrain_attempts=0)
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
