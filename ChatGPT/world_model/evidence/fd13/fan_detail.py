"""One bounded finer view inside the retained northern fan field; no new landscape."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image
import numpy as np
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
parent=read(R/'ChatGPT/world_model/evidence/di13/fan_detail_r1/out/REPORT.json')['requests'][0];e=parent['returned_extent']
box=[125,590,800,1190];xmin=e['xmin']+box[0]/1050*(e['xmax']-e['xmin']);xmax=e['xmin']+box[2]/1050*(e['xmax']-e['xmin']);ymax=e['ymax']-box[1]/1650*(e['ymax']-e['ymin']);ymin=e['ymax']-box[3]/1650*(e['ymax']-e['ymin'])
base='https://gis.wildlife.ca.gov/images/rest/services/Base_Remote_Sensing/NAIP_2022/ImageServer'
params=dict(f='json',bbox=','.join(map(str,[xmin,ymin,xmax,ymax])),bboxSR=3857,imageSR=3857,size='4000,3556',format='png',transparent='true',interpolation='RSP_BilinearInterpolation')
url=base+'/exportImage?'+urlencode(params)
with verified_windows_response(url,100000,a.out/'metadata',request_seconds=12):pass
meta=read(a.out/'metadata/response.bin');assert 'error' not in meta and meta['width']==4000 and meta['height']==3556
assert meta['href'].startswith('https://gis.wildlife.ca.gov/')
with verified_windows_response(meta['href'],35000000,a.out/'pixels',request_seconds=20):pass
p=a.out/'pixels/response.bin';im=Image.open(p);im.verify();im=Image.open(p).convert('RGBA');assert im.size==(4000,3556);arr=np.asarray(im);assert np.all(arr[:,:,3]==255)
im.thumbnail((1600,1600));im.save(a.out/'RAW.png')
report=dict(source='USDA NAIP 25-26 June 2022 via CDFW',parent_sha256=parent['sha256'],parent_preview_box=box,
 requested_bbox_3857=[xmin,ymin,xmax,ymax],returned_extent=meta['extent'],width=4000,height=3556,pixels=14224000,
 approximate_ground_spacing_m=2.25,original_source_spacing_m=.6,path=p.relative_to(R).as_posix(),sha256=sha(p),bytes=p.stat().st_size,
 metadata_path=(a.out/'metadata/response.bin').relative_to(R).as_posix(),metadata_sha256=sha(a.out/'metadata/response.bin'),url=url,
 limits=['One finer retained-window detail, not another example or completed works/role qualification.','Raw resized viewing copy is not a styled review layout.'],new_layouts=0,source_admissions=0)
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
