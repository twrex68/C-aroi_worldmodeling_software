"""Bounded scratch successor of sa13 mapping_routes.py; configured public URLs."""
import argparse,hashlib,json,time,sys,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out','manifest'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
m=read(a.manifest);start=time.monotonic()
def fetch(row):
    row=dict(row)
    try:
        folder=a.out/row['id']
        with verified_windows_response(row['url'],row['limit_bytes'],folder,request_seconds=row['seconds']):pass
        p=folder/'response.bin';obj=read(p);assert not obj.get('error'),obj.get('error')
        row.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=sha(p),bytes=p.stat().st_size)
        if 'layers' in obj:row['layers']=[dict(id=x['id'],name=x['name'],geometry_type=x.get('geometryType'),fields=[f['name'] for f in x.get('fields',[])]) for x in obj['layers']]
        if 'features' in obj:row.update(features=len(obj['features']),exceeded_transfer_limit=obj.get('exceededTransferLimit',False))
        if 'objectIds' in obj:row.update(object_ids=len(obj['objectIds'] or []),id_field=obj.get('objectIdFieldName'))
    except Exception as exc:row.update(status='FAILED',failure=f'{type(exc).__name__}: {exc}')
    return row
with ThreadPoolExecutor(max_workers=m.get('reader_threads',1)) as pool:rows=list(pool.map(fetch,m['requests']))
(a.out/'REPORT.json').write_text(json.dumps(dict(responses=rows,seconds=time.monotonic()-start,manifest_sha256=sha(a.manifest),qualified=False),indent=2)+'\n',encoding='utf-8')
print(json.dumps(rows,indent=2))
