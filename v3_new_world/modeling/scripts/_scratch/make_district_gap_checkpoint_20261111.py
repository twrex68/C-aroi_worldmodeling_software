"""Advance immutable collection snapshot/readback paths using the existing producers.
REUSE: district_snapshot_r5_20261111.py and district_final_readback_r3_20261111.py.
Only output/input generation names change; scientific checks remain unchanged.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
for old,new,replacements in [
 ('district_snapshot_r5_20261111.py','district_snapshot_r6_20261111.py',{'district_snapshot_r5_20261111':'district_snapshot_r6_20261111'}),
 ('district_final_readback_r3_20261111.py','district_final_readback_r4_20261111.py',{'district_final_readback_r3_20261111':'district_final_readback_r4_20261111','district_snapshot_r5_20261111':'district_snapshot_r6_20261111'})]:
    text=(P/old).read_text(encoding='utf-8')
    for before,after in replacements.items():
        assert before in text
        text=text.replace(before,after)
    with (P/new).open('x',encoding='utf-8',newline='\n') as f:f.write(text)
