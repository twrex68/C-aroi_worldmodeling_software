"""Correct source-profile legend and crowded world-locator labels.
REUSE CHECK: inspector33's retained first plate, same data/axes/layout.
No new extraction, fit, source data or terrain. First plate remains preserved.
"""
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'_scratch'
s=(p/'earth_source_inspection_20261031_v33.py').read_text(encoding='utf-8')
old="draw.text((25,3780),'The previously rejected target profiles are not pictured as successful terrain; accepted alignment remains unchanged.',font=small,fill='black')"
new="draw.text((25,3780),'Magenta curves = traced courses; magenta boxes in imagery = earlier source selections. No terrain has changed.',font=small,fill='black')"
assert s.count(old)==1;s=s.replace(old,new)
old=";draw.text((px+5,py-11),str(i+1),font=small,fill='black')"
assert s.count(old)==1;s=s.replace(old,'')
old="source_sha256=sr['payload_sha256'],records=records"
assert s.count(old)==1;s=s.replace(old,"source_sha256=sr['payload_sha256'],inspector_sha256=digest(__file__),renderer_sha256=digest(RD.__file__),records=records")
(p/'earth_source_inspection_20261031_v34.py').write_text(s,encoding='utf-8',newline='\n')
print('Inspector34: clarified existing imagery boxes; separate locator points')
