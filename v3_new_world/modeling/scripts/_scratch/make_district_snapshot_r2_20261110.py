"""Version the collection snapshot, excluding diagnostic probes and rejected trials."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'district_snapshot_20261110.py').read_text(encoding='utf-8')
s=s.replace('district_snapshot_20261110/out','district_snapshot_r2_20261110/out')
s=s.replace("    raw=p.read_bytes();j=json.loads(raw);ident=j.get('id')","    if any(k in p.parts[-3] for k in ['_probe_','_r4_proof_','_r5_proof_']):continue\n    raw=p.read_bytes();j=json.loads(raw);ident=j.get('id')\n    if j.get('probe_only'):continue")
with (p/'district_snapshot_r2_20261110.py').open('x',encoding='utf-8') as f:f.write(s)
