"""Explicitly refuse a disconnected source basin graph with no shared pass.
REUSE CHECK: v31 source basin helper; this guards its empty-edge diagnostic
before sparse MST assembly, preserving every connected-domain calculation.
"""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v31.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='5daab6710b9923b44575cf672cf5a42e8e3c548fc34bb142f7dd93f04f94af7b'
body=raw.decode()
mark='    pp=np.concatenate([p for p,q,dy,dx in pairs]);qq=np.concatenate([q for p,q,dy,dx in pairs])'
assert body.count(mark)==1;body=body.replace(mark,"    if not pairs:raise ValueError('Disconnected source-guided editable domain')\n"+mark)
mark='    p=p[different];q=q[different];a=a[different];b=b[different]'
assert body.count(mark)==1;body=body.replace(mark,"    if not different.any():raise ValueError('Disconnected source-guided editable domain')\n"+mark)
data=('# REUSE CHECK v32: explicit empty-pass disconnected-domain refusal; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v32.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
