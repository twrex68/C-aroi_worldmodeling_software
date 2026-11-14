"""List only the four pinned source folders for spatial-lineage metadata."""
import argparse,json,hashlib,sys,traceback,xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlencode,urlparse
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dv13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
items=read(D/'reconcile_r1/out/REPORT.json')['groups'][0]['items']
def fetch(x):
 u=urlparse(x['downloadURL']);assert u.hostname=='prd-tnm.s3.amazonaws.com';prefix=u.path.strip('/').rsplit('/',1)[0]+'/';ident=prefix.rstrip('/').rsplit('/',1)[-1]
 q=dict(id=ident,prefix=prefix,url='https://prd-tnm.s3.amazonaws.com/?'+urlencode({'list-type':2,'prefix':prefix,'max-keys':100}));folder=a.out/ident
 try:
  with verified_windows_response(q['url'],500000,folder,request_seconds=4):pass
  p=folder/'response.bin';doc=ET.parse(p).getroot();ns={'s':'http://s3.amazonaws.com/doc/2006-03-01/'}
  assert doc.findtext('s:IsTruncated',namespaces=ns)=='false','Incomplete listing retained; no inference from absence'
  q.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),entries=[dict(key=e.findtext('s:Key',namespaces=ns),size=int(e.findtext('s:Size',namespaces=ns)),etag=e.findtext('s:ETag',namespaces=ns),last_modified=e.findtext('s:LastModified',namespaces=ns)) for e in doc.findall('s:Contents',ns)])
 except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return q
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(fetch,items))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,elevation_bytes_downloaded=0,source_admissions=0,limits=['Listing is metadata only. Missing a sidecar here does not prove no source lineage exists elsewhere.']),indent=2)+'\n',encoding='utf-8')
print(json.dumps([dict(id=x['id'],status=x['status'],entries=len(x.get('entries',[]))) for x in rows]))
