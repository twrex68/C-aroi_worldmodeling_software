"""Advance immutable snapshot/readback paths after verified DEMNAS recovery.
REUSE: make_district_gap_checkpoint_20261111.py, path changes only.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
for old,new,replacements in [
 ('district_snapshot_r6_20261111.py','district_snapshot_r7_20261111.py',{'district_snapshot_r6_20261111':'district_snapshot_r7_20261111'}),
 ('district_final_readback_r4_20261111.py','district_final_readback_r5_20261111.py',{'district_final_readback_r4_20261111':'district_final_readback_r5_20261111','district_snapshot_r6_20261111':'district_snapshot_r7_20261111'})]:
 s=(P/old).read_text(encoding='utf-8')
 for before,after in replacements.items():
  assert before in s
  s=s.replace(before,after)
 with (P/new).open('x',encoding='utf-8',newline='\n') as f:f.write(s)
