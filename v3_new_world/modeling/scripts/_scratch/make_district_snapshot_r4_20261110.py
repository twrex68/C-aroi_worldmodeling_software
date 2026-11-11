"""Preserve snapshot r3 and version the close for the final A5 access check."""
from pathlib import Path
p=Path(__file__).parent
s=(p/'district_snapshot_r3_20261110.py').read_text(encoding='utf-8').replace('district_snapshot_r3_20261110/out','district_snapshot_r4_20261110/out')
with (p/'district_snapshot_r4_20261110.py').open('x',encoding='utf-8') as f:f.write(s)
