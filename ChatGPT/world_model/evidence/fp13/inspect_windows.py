"""Six raw dated-image crops and exact registered window metadata, no layout."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Transformer
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
D=R/'ChatGPT/world_model/evidence/fr13';rep=read(D/'imagery_r1/out/REPORT.json');e=rep['returned_extent']
file=R/rep['path'];assert sha(file)==rep['sha256'];img=Image.open(file).convert('RGBA');arr=np.asarray(img)
assert np.all(arr[:,:,3]==255)
crs=read(R/'ChatGPT/world_model/evidence/dq13/masks_r1/out/REPORT.json')['crs'];tr=Transformer.from_crs(crs,3857,always_xy=True)
points=read(D/'imagery_verify_r1/out/VERIFY.json')['complete_registered_1km_image_supported_alluvial_windows']
with np.load(R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz') as f:keys=f.files;data={k:f[k] for k in f.files}
with np.load(R/'ChatGPT/world_model/evidence/fd13/sector_r1/out/SECTOR.npz') as f:newholds=f['new_observed_holds']
rows=[]
for number,(row,col) in enumerate(points,1):
 x0=col*50-25000;x1=x0+1000;y1=25000-row*50;y0=y1-1000
 def pixels(xs,ys):
  mx,my=tr.transform(xs,ys)
  return (np.asarray(mx)-e['xmin'])/(e['xmax']-e['xmin'])*rep['width'],(e['ymax']-np.asarray(my))/(e['ymax']-e['ymin'])*rep['height']
 px,py=pixels([x0,x1,x1,x0],[y1,y1,y0,y0])
 cx,cy=pixels([x0-150,x1+150,x1+150,x0-150],[y1+150,y1+150,y0-150,y0-150])
 box=[int(np.floor(cx.min())),int(np.floor(cy.min())),int(np.ceil(cx.max())),int(np.ceil(cy.max()))]
 assert 0<=box[0]<box[2]<=rep['width'] and 0<=box[1]<box[3]<=rep['height']
 path=a.out/f'W{number}_RAW.png';img.crop(box).save(path)
 eligible=data['alluvial_after_review'][row:row+20,col:col+20]&~newholds[row:row+20,col:col+20]
 assert eligible.all()
 masks={k:int(v[row:row+20,col:col+20].sum()) for k,v in data.items() if v.shape==(1000,1000) and v.dtype==bool}
 rows.append(dict(id=f'W{number}',row=row,col=col,size_cells=20,area_km2=1.,local_bounds=[x0,y0,x1,y1],
  crop_box=box,core_crop_polygon=[[float(x-box[0]),float(y-box[1])] for x,y in zip(px,py)],
  crop_path=path.relative_to(R).as_posix(),crop_sha256=sha(path),known_masks=masks))
result=dict(windows=rows,source_image_path=rep['path'],source_image_sha256=rep['sha256'],extent=e,
 image_size=[rep['width'],rep['height']],source_date='2024-06-15',grid_keys=keys,
 source_admissions=0,new_layouts=0,inspection_pending=True)
(a.out/'WINDOWS.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(windows=len(rows),grid_keys=keys)))
