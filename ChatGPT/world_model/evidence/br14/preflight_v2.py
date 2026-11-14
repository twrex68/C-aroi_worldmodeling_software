"""Identity and baseline-witness check; no terrain constructor invocation."""
import argparse,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
import numpy as np
import l3_plains_stage_v142 as plains
from world_model.drainage_contracts import baseline_witness
from world_model.district_carver import condition_targets
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads((a.root/'ChatGPT/world_model/evidence/fi13/prepare_r1/out/NEXT_ROUND_PLAN.json').read_text(encoding='cp1252'))
binding=read(Path(__file__).parent/'registration_r1/out/REGISTRATION.json');assert binding['passed'];assert binding['original_profile']==plan['profile'];profile_path=a.root/binding['corrected_profile']['path'];assert sha(profile_path)==binding['corrected_profile']['sha256'];profile=read(profile_path)
for rel,h in profile['code'].items():assert sha(a.root/rel)==h,rel
for item in profile['inputs'].values():assert sha(a.root/item['path'])==item['sha256']
measurements=read(a.root/profile['inputs']['measurements']['path'])
for item in measurements['code']+[measurements['manifest'],measurements['profile']]:assert sha(a.root/item['path'])==item['sha256']
targets,_=condition_targets(measurements,profile['seed'])
with np.load(a.root/profile['inputs']['terrain']['path']) as f:arrays={k:f[k] for k in f.files}
z=arrays['height_m'];fixed=arrays['authored_fixed']|arrays['context_fixed'];ports=arrays['outlets']
assert z.shape==(256,256) and z.dtype==np.float32 and fixed.sum()==1274
_,geometry=plains.district_latlon_geometry(profile['metric_frame'],z.shape)
r,order,drops,metadata=baseline_witness(z,fixed,ports,geometry,minimum_grade=profile['connectivity']['minimum_grade'])
assert np.all((r<0)==ports.ravel())
for source,target in profile['required_connections']:
    cursor=source;seen=set()
    while cursor>=0 and cursor!=target and cursor not in seen:seen.add(cursor);cursor=int(r[cursor])
    assert cursor==target
lengths={name:np.hypot(geometry[k],geometry[l])*1000 for name,k,l in (('north','gyy','gxy'),('east','gyx','gxx'))}
result=dict(passed=True,cells=z.size,fixed_cells=int(fixed.sum()),ports=int(ports.sum()),
    profile_sha256=sha(profile_path),baseline_sha256=profile['inputs']['terrain']['sha256'],targets=targets,
    witness_edges=int((r>=0).sum()),witness=metadata,
    physical_spacing_m={k:[float(v.min()),float(v.max())] for k,v in lengths.items()},
    constructor_invoked=False,output_budget_bytes=100000000,job_memory_limit_bytes=4294967296,
    working_array_input_bytes=sum(v.nbytes for v in arrays.values()),
    memory_caveat='Prior 15,851-cell fixture and 65,536-cell component job measurements are bounded evidence, not full-size memory certification.')
(a.out/'PREFLIGHT.json').write_text(json.dumps(result,indent=2)+'\n')
