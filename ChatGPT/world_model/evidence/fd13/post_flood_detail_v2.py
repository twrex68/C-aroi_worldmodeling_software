"""One dated 2024 comparison of the retained fan sector, through official USDA."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
from urllib.parse import urlencode
from PIL import Image
import numpy as np
from c1_etopo_windows_v11 import verified_windows_response
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fd13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
old=read(D/'detail_r1/out/REPORT.json');cat=read(D/'usda_r1/out/catalogue/response.bin')['features'];assert len(cat)==12
rejected=[f['attributes'] for f in cat if not (f['attributes'].get('year_ts')==2024 and '_060_2024' in f['attributes']['Name'])]
cat=[f for f in cat if f['attributes'].get('year_ts')==2024 and '_060_2024' in f['attributes']['Name']];assert len(cat)==4 and len(rejected)==8
ids=[f['attributes']['OBJECTID'] for f in cat];base=read(D/'usda_r1/out/REPORT.json')['base'];e=old['returned_extent']
p=dict(f='json',bbox=','.join(str(e[k]) for k in ('xmin','ymin','xmax','ymax')),bboxSR=3857,imageSR=3857,size='2000,1778',format='png',transparent='true',bandIds='0,1,2',interpolation='RSP_BilinearInterpolation',mosaicRule=json.dumps(dict(mosaicMethod='esriMosaicLockRaster',lockRasterIds=ids,mosaicOperation='MT_FIRST')))
url=base+'/exportImage?'+urlencode(p)
with verified_windows_response(url,100000,a.out/'metadata',request_seconds=12):pass
meta=read(a.out/'metadata/response.bin');assert 'error' not in meta and meta['width']==2000 and meta['height']==1778
assert meta['href'].startswith('https://apps.geo.fpac.usda.gov/')
with verified_windows_response(meta['href'],14000000,a.out/'pixels',request_seconds=15):pass
file=a.out/'pixels/response.bin';im=Image.open(file);im.verify();arr=np.asarray(Image.open(file).convert('RGBA'));assert arr.shape==(1778,2000,4) and np.all(arr[:,:,3]==255)
im=Image.fromarray(arr);im.thumbnail((1600,1600));im.save(a.out/'RAW.png')
report=dict(source='USDA official current NAIP',locked_ids=ids,frame_names=[f['attributes']['Name'] for f in cat],
 dates=sorted({f['attributes']['Name'][-8:] for f in cat}),original_resolution_m=.6,approximate_export_ground_spacing_m=4.5,
 width=2000,height=1778,pixels=3556000,returned_extent=meta['extent'],prior_image_sha256=old['sha256'],path=file.relative_to(R).as_posix(),sha256=sha(file),bytes=file.stat().st_size,
 url=url,metadata_path=(a.out/'metadata/response.bin').relative_to(R).as_posix(),metadata_sha256=sha(a.out/'metadata/response.bin'),
 catalogue_overviews_excluded=rejected,source_admissions=0,new_layouts=0,limitation='Dated partial landscape comparison only; exact local change and role masks still require inspection.')
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

