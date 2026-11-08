"""Fetch the primary paper XML as inert evidence; no package/code install."""
from pathlib import Path
import urllib.request,json,hashlib,os,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';out=ev/'river_profile_source_read_20261107';work=ev/'_w_rpsr_20261107';out.mkdir();work.mkdir()
url='https://esurf.copernicus.org/articles/5/821/2017/esurf-5-821-2017.xml'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as response:
 data=response.read(12*1024*1024+1)
 if len(data)>12*1024*1024:raise ValueError('Evidence download exceeds guard')
with (out/'paper.xml').open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())
tree=ET.fromstring(data);blocks=[]
for node in tree.iter():
 if node.tag.split('}')[-1] in ('title','p','disp-formula'):blocks.append(' '.join(''.join(node.itertext()).split()))
text='\n\n'.join(blocks)
with (out/'paper_text.txt').open('x',encoding='utf-8') as f:f.write(text);f.flush();os.fsync(f.fileno())
with (out/'READBACK.json').open('x') as f:json.dump(dict(url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),text_blocks=len(blocks),terrain_attempts=0,layouts=0),f,indent=2)
print(len(data),len(blocks),flush=True)
