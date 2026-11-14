"""One bounded recovery of the failed local fan image; preserve the 500 reply."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from PIL import Image
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
p=R/'ChatGPT/world_model/evidence/gq13/local_r1/out/REPORT.json';d=json.loads(p.read_text());row=next(x for x in d['guadix'] if x['id']=='fan_708443');assert row['status']=='FAILED';row=dict(row,prior_failure=row['failure'],prior_report_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
try:
    with verified_windows_response(row['url'],3000000,a.out/'request',request_seconds=8):pass
    q=a.out/'request/response.bin'
    with Image.open(q) as im:im.load();assert im.size==(775,775)
    row.update(status='RETAINED',path=q.relative_to(R).as_posix(),sha256=hashlib.sha256(q.read_bytes()).hexdigest());row.pop('failure')
except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
(a.out/'REPORT.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row))
