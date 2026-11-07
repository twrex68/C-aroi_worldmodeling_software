"""Correct the optional contact-profile report; numerical paths unchanged."""
import ast,hashlib
from pathlib import Path
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v43.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='59f8fbc1ff8def12eed68b48021366037defc4ba7fc3930339e0d1c07ac6373f'
body=raw.decode();old="selection='Largest compatible complete source tree; shortest feasible original-source receiving course; minimum 3x3 receiving-context squared height mismatch; deterministic ties.',"
new="selection=('Largest compatible complete source tree; shortest feasible original-source receiving course; minimum mean-square source-gradient residual across all shared cardinal contacts, with receiving-stencil fallback for diagonal-only contacts; deterministic ties.' if junction_metric=='contact_profile' else 'Largest compatible complete source tree; shortest feasible original-source receiving course; minimum 3x3 receiving-context squared height mismatch; deterministic ties.'),"
assert body.count(old)==1;body=body.replace(old,new)
assert body.replace(new,old)==raw.decode()
ast.parse(body);p=here/'l3_plains_stage_v44.py';data=body.encode()
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
