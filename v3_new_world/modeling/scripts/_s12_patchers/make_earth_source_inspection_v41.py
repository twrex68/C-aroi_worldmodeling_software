"""Move the highest chart tick inside its axes; preserve all terrain/rendering."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]
s=(p/'_scratch/earth_source_inspection_20261031_v40.py').read_text(encoding='utf-8')
before="draw.text((left+4,yp-22),f'{value:.2f}'"
after="draw.text((left+4,max(top+4,yp-22)),f'{value:.2f}'"
assert s.count(before)==1
target=p/'_scratch/earth_source_inspection_20261031_v41.py';assert not target.exists();target.write_text(s.replace(before,after),encoding='utf-8');print(target)
