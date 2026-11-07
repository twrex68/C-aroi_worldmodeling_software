"""Fix RGB locator dimensions in inspector57; source evidence unchanged."""
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v57.py').read_text(encoding='utf-8')
assert s.count('lh,lw=loc.shape;')==1
d=p/'earth_source_inspection_20261031_v58.py';assert not d.exists()
d.write_text(s.replace('lh,lw=loc.shape;','lh,lw=loc.shape[:2];'),encoding='utf-8')
