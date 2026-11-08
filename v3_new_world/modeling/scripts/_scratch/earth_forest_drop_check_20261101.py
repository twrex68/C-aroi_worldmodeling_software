"""Qualify optional required drops without fitting or changing terrain.
REUSE CHECK: F58/F59 forest witness, actual saved certificate/diagnosed ports.
"""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
import l3_plains_stage_v58 as OLD
import l3_plains_stage_v59 as NEW
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'forest_drop_check_20261101';out.mkdir();start=time.perf_counter()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
cfg=read(ev/'all_rows_profile_20261101/profile.json')
with np.load(cfg['source']) as d:base=d['baseline_m'].astype(float);valid=d['valid']
with np.load(cfg['guard']) as d:free=d['allowed'];r=d['receivers'].copy()
with np.load(cfg['witness']) as d:edges=d['edges'];old_drops=d['drops']
with np.load(Path(cfg['output'])/'terrain_75m.npz') as d:z=d['height_m']
r.ravel()[edges[:,0]]=edges[:,1]
old=OLD.prescribed_forest_witness(base,z,valid,free,r);null=NEW.prescribed_forest_witness(base,z,valid,free,r)
assert old[3]==null[3] and all(np.array_equal(a,b,equal_nan=True) for a,b in zip(old[:3],null[:3]))
required=np.zeros(base.shape);required.ravel()[edges[:,0]]=old_drops
diagnosis=read(ev/'detail_loss_diagnosis_20261101/READBACK.json');tol=min(1e-7,float(old_drops.min())/4)
for item in diagnosis['requirements']:
 p=item['p'];assert r.ravel()[p]==item['receiver']
 required.ravel()[p]=max(required.ravel()[p],item['required_drop_m']+4*tol)
proof,e,drops,report=NEW.prescribed_forest_witness(base,z,valid,free,r,minimum_edge_drop_m=required)
result=dict(status='FIXED_INTERFACE_REQUIREMENTS_CHECK_NOT_TERRAIN',default_exact=True,forest=report,requirements=len(diagnosis['requirements']),maximum_required_drop_m=float(required.max()),producer_sha256=hashlib.sha256(Path(NEW.__file__).read_bytes()).hexdigest(),terrain_attempts=0)
if proof is not None:
 assert np.array_equal(proof[~free],base[~free],equal_nan=True)
 actual=proof.ravel()[e[:,0]]-proof.ravel()[e[:,1]];assert np.all(actual>=drops)
 assert all(proof.ravel()[i['p']]-proof.ravel()[i['receiver']]>i['required_drop_m'] for i in diagnosis['requirements'])
 result.update(all_required_dominance_proven=True,maximum_witness_adjustment_m=float(np.max(abs(proof[free]-z[free]))),minimum_slack_m=float((actual-drops).min()))
 # Save the derived constraints, not the feasibility witness as terrain.
 with (out/'required_drops.npz').open('xb') as f:np.savez_compressed(f,minimum_edge_drop_m=required);f.flush();os.fsync(f.fileno())
 result['payload_sha256']=hashlib.sha256((out/'required_drops.npz').read_bytes()).hexdigest()
result['seconds']=time.perf_counter()-start
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
