"""Bounded 8 m image views of the two mapped fan-field sectors, from the pinned state mirror."""
import argparse,json,hashlib,sys,traceback,math
from pathlib import Path
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tr=Transformer.from_crs(read(P/'masks_r1/out/REPORT.json')['crs'],3857,always_xy=True);base='https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer';jobs=[]
for ident,b in [('fan_north',[-5000,0,9000,22000]),('fan_south',[-5000,-22000,9000,0])]:
 x,y=tr.transform([b[0],b[2],b[2],b[0]],[b[1],b[1],b[3],b[3]]);bbox=[min(x),min(y),max(x),max(y)]
 params=dict(f='json',bbox=','.join(map(str,bbox)),bboxSR=3857,imageSR=3857,size='1750,2750',format='png',transparent='true',interpolation='RSP_BilinearInterpolation')
 jobs.append(dict(id=ident,source_window_aeqd=b,requested_bbox_3857=bbox,url=base+'/exportImage?'+urlencode(params)))
def fetch(row):
 try:
  with verified_windows_response(row['url'],1000000,a.out/row['id'],request_seconds=15):pass
  p=a.out/row['id']/'response.bin';v=read(p);assert 'error' not in v and v['width']==1750 and v['height']==2750;assert v['href'].startswith('https://gis.wildlife.ca.gov/');row.update(metadata_path=p.relative_to(R).as_posix(),metadata_sha256=sha(p),returned_extent=v['extent'])
  with verified_windows_response(v['href'],12000000,a.out/(row['id']+'_pixels'),request_seconds=15):pass
  p=a.out/(row['id']+'_pixels')/'response.bin';im=Image.open(p);im.load();assert im.size==(1750,2750);row.update(status='RETAINED',path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size,pixels=1750*2750);im.thumbnail((1050,1650));im.save(a.out/(row['id']+'_raw.png'))
 except Exception as e:row.update(status='FAILED',failure=f'{type(e).__name__}: {e}')
 return row
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(fetch,jobs))
(a.out/'REPORT.json').write_text(json.dumps(dict(requests=rows,native_image_m=.6,overview_ground_spacing_approx_m=8,source_admissions=0),indent=2)+'\n');print(json.dumps([dict(id=r['id'],status=r['status'],bytes=r.get('bytes')) for r in rows]))
