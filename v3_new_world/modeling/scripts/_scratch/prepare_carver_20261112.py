"""Prepare one manufactured domain and inspect actual-unit bindings, no rendering.
REUSE CHECK: existing descriptor identities, saved unit support and chain adapter.
No Earth height arrays enter the manufactured generation profile.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from world_model.district_carver import CODE_PATHS

R=Path(__file__).resolve().parents[4]
B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ident=lambda p:dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
n=256; spacing=50.
y,x=np.mgrid[:n,:n]
z=(100.+.005*(n-1-y)*spacing+.02*np.abs(x-n//2)*spacing).astype(np.float32)
authored=np.zeros(z.shape,bool);authored[:,n//2]=True
context=np.zeros(z.shape,bool);context[[0,-1],:]=True;context[:,[0,-1]]=True
outlets=np.zeros(z.shape,bool);outlets[-1,:]=True
np.savez_compressed(a.out/'CONTROLS.npz',height_m=z,authored_fixed=authored,context_fixed=context,outlets=outlets)
p=dict(schema='district-carver-component-v1',generation_id='manufactured-a1-20261112-r1',
    world_id='component-fixture-not-cearoi',height_datum='manufactured local metres',
    spacing_m=spacing,control_role='manufactured_component_fixture',seed=20261112,context_taper_m=1000.,
    required_connections=[[n//2,(n-1)*n+n//2]],
    inputs=dict(terrain=ident(a.out/'CONTROLS.npz'),
        measurements=ident(B/'dqi12/measure_r1/out/DESCRIPTORS.json'),
        verification=ident(B/'dqi12/verify_r1/out/REPORT.json')),
    code={rel:sha(R/rel) for rel in CODE_PATHS})
(a.out/'PROFILE.json').write_text(json.dumps(p,indent=2)+'\n',encoding='utf-8')
f=B/'unit1_50m_support_20261111/out/read_support.npz'
assert sha(f)=='95e5ef82cbe839e8210f886c37a2d0b1e99976636fe4c2212c28a0b5fb427681'
with np.load(f,allow_pickle=False) as data:
    fields={k:dict(shape=list(data[k].shape),dtype=str(data[k].dtype)) for k in data.files}
    counts={k:int(np.count_nonzero(data[k])) for k in ('valid','authored_protected','water','native_basin_locator')}
inspection=dict(control_support=ident(f),fields=fields,counts=counts,
    control_only=True,real_unit_generated=False,editable_domain_bound=False,
    complete_authored_course_bound=False,receiving_shore_bound=False,
    rule='Locator boundary and incidental receiver paths cannot become authored obligations',
    next_binding='Register editable extent, authored course and receiving continuation against accepted geography; inspect concrete overlaps before real-unit carving')
(a.out/'REAL_UNIT_BINDINGS.json').write_text(json.dumps(inspection,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(profile=str(a.out/'PROFILE.json'),fixture_cells=n*n,spacing_m=spacing,real_unit_generated=False)))
