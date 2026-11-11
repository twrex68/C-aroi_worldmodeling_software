"""Test whether the uniform fine service can serve small numeric requests."""
from pathlib import Path
p=Path(__file__).parent;s=(p/'district_demnas_samples_20261110.py').read_text(encoding='utf-8')
s=s.replace("        cx,cy=Transformer", "        n=256;h=n*25/2;result['probe_only']=True\n        cx,cy=Transformer")
with (p/'district_demnas_probe_r2_20261110.py').open('x',encoding='utf-8') as f:f.write(s)
