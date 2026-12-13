from pathlib import Path
import numpy as np,json
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent
z=[np.load(p/(m+'.npz')) for m in ['published','no_smoothing','single_scale','repeat']]
a=z[0]['height']
out={}
for f in z:
 r=f['receivers'].ravel()
 i=np.arange(r.size)
 assert np.all((r>=0)&(r<r.size))
 print(np.unique(r==i,return_counts=True))
 assert np.max(np.abs(r//256-i//256))<=1 and np.max(np.abs(r%256-i%256))<=1
 delta=f['height']-a
 out[Path(f.fid.name).stem]=dict(changed_receivers=int((r!=z[0]['receivers'].ravel()).sum()),changed_cells=int(np.count_nonzero(delta)),rms_m=float(np.mean(delta**2)**.5),peak_abs_m=float(abs(delta).max()))
print(out)
(p/'contrast.json').write_text(json.dumps(out,indent=2))
ref=np.load(p.parent/'feeder-dem.npz')['coarse_m']
assert ref.shape==(200,200)
im=Image.new('RGB',(1380,768),'#f5f4ef')
d=ImageDraw.Draw(im)
for j,(title,h) in enumerate(zip(['Published settings','No cliff smoothing','One grid level','Phantom Creek / DEM'],[f['height'][28:-28,28:-28] for f in z[:3]]+[ref])):
 x=12+j*342
 d.text((x,8),title,fill='#162e3a',font=ImageFont.truetype('arialbd.ttf',21))
 for k,s in enumerate([1,-1]):
  y,xs=np.gradient(h,50)
  v=(.5*y+s*.5*xs+np.sqrt(.5))/np.sqrt(1+y*y+xs*xs)
  im.paste(Image.fromarray(np.uint8(255*np.clip(v,0,1))).resize((330,330),Image.Resampling.LANCZOS),(x,44+k*342))
d.text((12,729),'10 km square   /   50 m cells   /   Northwest above, northeast below   /   Same shading and vertical scale   /   Independent landscapes',font=ImageFont.truetype('arial.ttf',19),fill='#162e3a')
im.save(p/'experiment.png')
