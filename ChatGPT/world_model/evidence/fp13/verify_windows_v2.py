"""Independent cell/convex-polygon and complete-segment checks for six windows."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
from PIL import Image
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fp13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=read(D/'qualification_r2/out/REPORT.json');windows=read(D/'windows_r1/out/WINDOWS.json')
for f in report['files']:assert sha(R/f['path'])==f['sha256']
image=Image.open(R/windows['source_image_path']).convert('RGBA');pixels=np.asarray(image)
with np.load(R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz') as f:height=f['height_m']
with np.load(D/'qualification_r2/out/MASKS.npz') as f:masks={k:f[k] for k in f.files}
poly=np.array(report['hold_geometries'][0]['geometry']['coordinates'][0][:-1]);count=0;crop_pixels=0
def touches_polygon(square):
 for points in (poly,square):
  for i in range(len(points)):
   vec=points[(i+1)%len(points)]-points[i];axis=np.array([-vec[1],vec[0]])
   p=poly@axis;q=square@axis
   if p.max()<q.min() or q.max()<p.min():return False
 return True
raw=np.zeros((20,20),bool)
for row in range(20):
 for col in range(20):
  x=4000+col*50;y=1000-row*50
  raw[row,col]=touches_polygon(np.array([[x,y],[x+50,y],[x+50,y-50],[x,y-50]]))
padded=np.pad(raw,1);expanded=np.zeros(raw.shape,bool)
for dy in range(3):
 for dx in range(3):expanded|=padded[dy:dy+20,dx:dx+20]
np.testing.assert_array_equal(expanded,masks['W1_hold']);assert int(expanded.sum())==63
for window,row in zip(windows['windows'],report['windows']):
 box=window['crop_box'];crop=np.asarray(Image.open(R/window['crop_path']).convert('RGBA'))
 np.testing.assert_array_equal(crop,pixels[box[1]:box[3],box[0]:box[2]]);crop_pixels+=crop.shape[0]*crop.shape[1]
 y,x=row['row'],row['col'];z=height[y:y+20,x:x+20];mask=masks[row['id']+'_eligible']
 assert int(mask.sum())==row['eligible_cells'] and bool(mask.all())==row['complete_registered_1km_window']
 if mask.all():assert float(z.max())-float(z.min())==row['full_window_height_range_m']
 for lag in (50,250,500):
  step=lag//50
  for axis,label in ((1,'grid_x'),(0,'grid_y')):
   values=[]
   for y0 in range(20 if axis==1 else 20-step):
    for x0 in range(20-step if axis==1 else 20):
     coords=[(y0,x0+k) if axis==1 else (y0+k,x0) for k in range(step+1)]
     if all(mask[yy,xx] for yy,xx in coords):
      q=coords[-1];values.append(float(z[q])-float(z[y0,x0]))
   observed=row['descriptors']['roles']['landscape_context']['lags'][str(lag)][label]
   assert len(values)==observed['pairs'];count+=len(values)
   np.testing.assert_allclose(np.percentile(values,[5,50,95]),observed['signed_difference_p05_p50_p95_m'],rtol=0,atol=0)
   np.testing.assert_allclose(np.percentile(np.abs(values),[5,50,95]),observed['absolute_difference_p05_p50_p95_m'],rtol=0,atol=0)
assert report['complete_context_windows']==5 and report['qualified_D11_core_windows']==0
result=dict(passed=True,source_cells_checked=2400,raw_crop_pixels_verified=crop_pixels,complete_segment_pairs_checked=count,
 independent_W1_polygon_intersection_and_padding=True,held_W1_cells=63,complete_context_windows=5,eligible_context_area_km2=report['eligible_context_area_km2'],
 core_windows_qualified=0,whole_landscape_admissions=0,newly_qualified_banks=0,new_layouts=0,
 limits='Measurement qualification is mixed landscape context only. Five whole windows plus partial W1 are not six regional examples or a D11 bank.')
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
