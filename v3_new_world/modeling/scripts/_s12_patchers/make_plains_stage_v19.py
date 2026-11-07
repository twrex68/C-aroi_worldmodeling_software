"""Repair affine-copy rejection after its controlled counterexample failed.
REUSE CHECK: extend v18's same adapter; centre/scale the design matrix instead
of loosening the tolerance. Preserve v18 and its failure record unchanged.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1]
raw=(here/'l3_plains_stage_v18.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='8b9d20775fca273edc26524a98885fca67b18722aa5c27204b53783aea2a7a10'
body=raw.decode('utf-8')
old="    affine=np.column_stack((tc,np.ones(len(tc))))\n"
new="""    # Centre and scale the regression so a large physical coordinate origin
    # does not turn roundoff into a false nonaffine deformation. Keep the
    # original machine-precision bound; do not tune it until a fixture passes.
    origin=tc.mean(axis=0);scale=np.ptp(tc,axis=0)
    if np.any(scale==0):raise ValueError('Degenerate feature control extent')
    affine=np.column_stack(((tc-origin)/scale,np.ones(len(tc))))
"""
assert body.count(old)==1;body=body.replace(old,new)
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(before[k]==after[k] for k in before if k!='adapt_earth_feature')
p=here/'l3_plains_stage_v19.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
