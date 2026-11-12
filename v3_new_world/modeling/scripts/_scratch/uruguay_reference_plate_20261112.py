"""One approved R117 layout: unchanged terrain, dated imagery and exact proposal.
REUSE CHECK: house renderer, paired context, physical scale and evidence hashes.
"""
from pathlib import Path
import argparse,hashlib,json,textwrap
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);O=ap.parse_args().out;O.mkdir()
rp=B/'urq12/out/REPORT.json';r=read(rp);v=read(B/'urv12/out/REPORT.json');assert v['passed'] and v['producer_report_sha256']==sha(rp)
assert sha(R/r['package']['path'])==r['package']['sha256']
with np.load(R/r['package']['path']) as f:a={k:f[k] for k in f.files}
with np.load(B/'aq12/out/uruguay_reference_screen.npz') as f:prior=f['candidate']
font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',33)
page=Image.new('RGB',(2400,2270),'white');d=ImageDraw.Draw(page)
def text(x,y,s,f=font):
 assert x+d.textlength(s,font=f)<2380,(x,s)
 assert y+f.size<page.height
 d.text((x,y),s,font=f,fill=(20,25,30))
def wrap(x,y,s,width=282):
 line=''
 for word in s.split():
  trial=(line+' '+word).strip()
  if d.textlength(trial,font=small)>width:text(x,y,line,small);y+=27;line=word
  else:line=trial
 if line:text(x,y,line,small);y+=27
 return y+14
z=a['height_m'];valid=a['valid'];keep=a['candidate'];photo=a['photo'][:3].transpose(1,2,0).copy()
relief=RD.render(np.where(valid,z,0),.025,exag=2,shade_transfer=(0.,1.))
relief[keep]=(relief[keep]*.65+np.array([220,175,65])*.35).astype('uint8')
held=valid&~keep;fresh=keep&~prior;edge=fresh&~binary_erosion(fresh,iterations=2)
for pic in (relief,photo):
 pic[held]=(pic[held]*.25+np.array([225,225,225])*.75).astype('uint8');pic[~valid]=[120,120,120];pic[edge]=[230,30,155]
photo[~a['image_coverage']]=[120,120,120]
def panel(pic,x,y,width=980,km=65):
 h=round(width*pic.shape[0]/pic.shape[1]);page.paste(Image.fromarray(pic).resize((width,h),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y,x+width,y+h),outline='black',width=2)
 length=round(width*10/km);d.line((x,y+h+25,x+length,y+h+25),fill='black',width=5);text(x+length+15,y+h+9,'10 km')
text(30,22,'Uruguay lomadas | eighth representative example proposed',title)
text(30,72,f"Screened landscape: {r['candidate_km2']:,.6f} km2 | South America | exact mask awaits author confirmation")
text(30,112,'Gold = candidate rolling-landscape support; pale grey = held; dark grey = missing. Magenta = newly screened support.')
text(30,160,'Unchanged 25 m DTM | full retained 65 km frame');text(1060,160,'Registered national aerial imagery | 2017-2018')
for x,pic in zip((30,1060),(relief,photo)):panel(pic,x,205)
for x in (30,1060):
 lo=round(980*300/2600);hi=round(980*2300/2600);d.rectangle((x+lo,205+lo,x+hi,205+hi),outline=(0,200,230),width=3)
y=205
for note in [
 'Cyan rectangle: existing 50 km study view. Recovery stayed inside it; 65 km retained context is unchanged.',
 'Centre: 33.25 S, 56.50 W. North up, UTM 21S. Light 315/45, x2; fixed shade 0-1.',
 f"Observed heights: {r['numeric_km2']:,.3f} km2. Image-supported: {r['image_supported_numeric_km2']:,.3f} km2.",
 '674.240 km2 from the earlier screen is preserved. New screened support: 551.753125 km2.',
 'Broad rolling interfluves and tributary valleys are useful context. Valley floors are not relabeled as rolling A1 core.',
 'Holds: forest/other cover, waterworks, roads, urban areas, coherent dark/bright ambiguity and visible worked features.',
 'Two native tiles and one imagery tile failed; unresolved support is held. No interpolation across missing terrain.',
 'Buffers are screening choices, not calibrated accuracy. Cultivation and minor works may remain.',
 'Mask confirmation accepts reference evidence only. No Earth copy/paste, fitted terrain or calibrated weights.'
]:y=wrap(2080,y,note)
assert y<1730
text(30,1270,'Western recovered context | same 25 x 20 km window and scale in both panels')
for x,pic in zip((30,1060),(relief,photo)):panel(pic[800:1600,300:1300],x,1315,width=980,km=25)
text(30,2150,'Credits: IDE Uruguay national photogrammetric DTM / orthophotos (2017-2018); MVOT DINOT 2015; IDE / MTOP features.',small)
text(30,2190,'Package SHA-256: '+r['package']['sha256'],small)
text(30,2230,'All retained heights and new-image pixels independently checked. Partial landscape support, not a complete catchment.',small)
p=O/'review_uruguay_reference.png';page.save(p)
(O/'REPORT.json').write_text(json.dumps(dict(layouts=1,plates=[dict(path=str(p.relative_to(R)),sha256=sha(p),dimensions=list(page.size),inputs=[r['package'],dict(path=str(rp.relative_to(R)),sha256=sha(rp))])],author_layout_approval='Approve one layout',mask_confirmation_pending=True,new_admission_km2=0),indent=2))
print(str(p))
