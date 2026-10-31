"""Reuse the source inspection for a bounded variable-sized discovery catalogue."""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1]
raw=(here/'_scratch/earth_source_inspection_20261031.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='f7de958b3257e40f39f78066c3686a5494aee9ac7701c127dc26097b0b4b99f0'
s=raw.decode('utf-8').replace('assert len(sources)==len(assets)==10','assert len(sources)==len(assets) and 1<=len(sources)<=12',1)
s=s.replace("        target=out/f'source_inspection_{i+1}.png';page.save(target)","        count=min(4,len(sources)-4*i)\n        page=page.crop((0,0,page.width,125+720*count))\n        target=out/f'source_inspection_{i+1}.png';page.save(target)",1)
ast.parse(s);target=here/'_scratch/earth_source_inspection_20261031_v2.py';data=s.encode('utf-8')
if target.exists():assert target.read_bytes()==data
else:target.write_bytes(data)
print(target.name,hashlib.sha256(data).hexdigest())
