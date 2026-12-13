from zipfile import ZipFile
from xml.etree import ElementTree as ET
from pathlib import Path
import json
z=ZipFile('Capacity.ods')
assert z.testzip()==None
r=ET.fromstring(z.read('content.xml'))
tabs=r.findall('.//{*}table')
def attr(a,k):
 return next((v for b,v in a.attrib.items() if b.endswith('}'+k)),None)
print('Filters',len(r.findall('.//{*}database-range')))
data=json.loads(Path('sheets.json').read_text('utf8'))
for t in tabs:
 k=attr(t,'name');rows=t.findall('.//{*}table-row')
 print(k,len(rows))
 if k in ('Capacity','Rates'):
  for n,a in enumerate(rows):
   for c in a:
    if attr(c,'formula'):print(n+1,attr(c,'value'),''.join(c.itertext()))
  continue
 exp=data[k][3]
 actual=[]
 for a in rows:
  vals=[]
  for c in a:
   v=attr(c,'value') or ''.join(c.itertext())
   vals.extend([v]*min(20,int(attr(c,'number-columns-repeated') or 1)))
  if any(vals):actual.append(vals)
 assert len(actual)==len(exp)+2,(k,len(actual))
 for x,y in zip(exp,actual[2:]):
  for v,q in zip(x,y):
   if type(v) in (float,int): assert abs(float(q)-v)<.00001,(k,v,q)
   else:assert ''.join(str(v or '').split())==''.join(q.split()),(k,str(v)[:65],q[:65])
print('verified')

