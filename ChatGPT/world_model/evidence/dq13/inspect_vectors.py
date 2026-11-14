"""Read the retained vector populations without installing GIS dependencies."""
import argparse,hashlib,json,struct,zipfile,traceback,sys
from pathlib import Path
from collections import Counter
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def dbf(blob):
 n,hlen,rlen=struct.unpack_from('<IHH',blob,4);fields=[]
 for pos in range(32,hlen-1,32):
  if blob[pos]==13:break
  name=blob[pos:pos+11].split(b'\0')[0].decode('ascii');typ=chr(blob[pos+11]);size=blob[pos+16];fields.append((name,typ,size))
 rows=[]
 for i in range(n):
  raw=blob[hlen+i*rlen:hlen+(i+1)*rlen];assert len(raw)==rlen and raw[:1]==b' ';pos=1;row={}
  for name,typ,size in fields:row[name]=raw[pos:pos+size].decode('cp1252').strip();pos+=size
  assert pos==rlen;rows.append(row)
 return fields,rows
out={}
with zipfile.ZipFile(D/'context_r1/out/geology_archive/response.bin') as z:
 name=next(n for n in z.namelist() if n.endswith('dvjQ_poly.dbf'));fields,rows=dbf(z.read(name))
 out['geology']=dict(fields=fields,count=len(rows),values={name:dict(Counter(r[name] for r in rows)) for name,_,_ in fields if len(set(r[name] for r in rows))<100},crs=z.read(name[:-4]+'.prj').decode())
 for suffix in ('Readme.txt','README.txt','SIM3013.met'):
  for n in z.namelist():
   if n.endswith(suffix):(a.out/n.rsplit('/',1)[-1]).write_bytes(z.read(n))
q=read(D/'acquire_r1/out/REPORT.json')
for row in q['requests']:
 if row['kind']=='quality' and row['id'].endswith('_dbf') and row['status']=='RETAINED':
  fields,rows=dbf((R/row['path']).read_bytes());out[row['id']]=dict(fields=fields,count=len(rows),values={name:dict(Counter(r[name] for r in rows)) for name,_,_ in fields if len(set(r[name] for r in rows))<100})
imgs=[]
for row in q['requests']:
 if row['kind']=='imagery' and row['status']=='RETAINED':imgs.extend(read(R/row['path'])['features'])
out['imagery']=dict(count=len(imgs),fields=imgs[0]['attributes'] if imgs else {},years=dict(Counter(str(f['attributes']['Year']) for f in imgs)),dates=dict(Counter(str(f['attributes']['acquisition_date']) for f in imgs)))
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
