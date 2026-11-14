"""Freeze the official project description and its explicit quality cautions."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
url='https://www.fisheries.noaa.gov/inport/item/79867/full-list';q=dict(url=url)
try:
 with verified_windows_response(url,1000000,a.out/'noaa',request_seconds=5):pass
 p=a.out/'noaa/response.bin';text=p.read_text(encoding='utf-8');assert 'CA_FEMAR9Southeast_D24' in text and '301013' in text
 q.update(status='RETAINED',path=p.relative_to(a.root).as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size)
except Exception as e:q.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
(a.out/'REPORT.json').write_text(json.dumps(dict(request=q,source_admissions=0,limits=['Project specifications and work-unit bounding boxes are not local error bounds or exact study attribution.','Temporal-change, low-confidence, snow and water polygons require local intersection checks.']),indent=2)+'\n',encoding='utf-8')
print(json.dumps(q))
