"""One approved full-domain component review, from immutable saved stages.
REUSE CHECK: cearoi_render_v2 house tint/hillshade and existing Pillow plates.
No regeneration, smoothing, fake geographic locator or source mosaic.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD

R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025/dcp12'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();a.out.mkdir(exist_ok=False)
c=B/'candidate_r3/out';s=read(c/'REPORT.json');v=read(B/'verify_r1/out/REPORT.json')
assert v['passed'] and v['candidate_report_sha256']==sha(c/'REPORT.json')
record=read(c/'journal/commit-000001.json');f=c/'journal'/record['blob']['path'];assert sha(f)==v['checkpoint_blob_sha256']
with np.load(f,allow_pickle=False) as data:arr={k:data[k] for k in data.files}
page=Image.new('RGB',(2520,2260),'white');draw=ImageDraw.Draw(page)
font=ImageFont.truetype('arial.ttf',24);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',37)
def text(x,y,value,f=font):
    assert x+draw.textlength(value,font=f)<2500,(x,value)
    assert y+f.size<page.height
    draw.text((x,y),value,font=f,fill=(20,25,30))
def wrap(x,y,value,width=745):
    line=''
    for word in value.split():
        trial=(line+' '+word).strip()
        if draw.textlength(trial,font=small)>width:text(x,y,line,small);y+=29;line=word
        else:line=trial
    if line:text(x,y,line,small);y+=29
    return y+15
def panel(pic,x,y,label):
    text(x,y,label);y+=42
    page.paste(Image.fromarray(pic).resize((768,768),Image.Resampling.NEAREST),(x,y))
    draw.rectangle((x,y,x+768,y+768),outline=(60,60,60),width=2)
    for km in (0,6.4,12.8):
        px=x+km/12.8*768;draw.line((px,y+768,px,y+775),fill='black',width=2)
        text(px-(50 if km==12.8 else 0),y+780,str(km),small)
    text(x+280,y+812,'Local east (km)',small);text(x,y-27,'N',small)
    draw.rectangle((x+30,y+709,x+176,y+752),fill='white')
    draw.line((x+43,y+740,x+163,y+740),fill='black',width=4);text(x+72,y+711,'2 km',small)

text(35,25,'A1 carver component: initialization, carving and explicit filling',title)
text(35,80,'Manufactured 12.8 x 12.8 km domain at 50 m | NOT Lishan/Palantine | Unreviewed geometry')
text(35,118,'Common house elevation tint and lighting; 2x vertical shading exaggeration; no smoothing or per-panel normalization.',small)
xs=(35,870,1705);auth=arr['authored_fixed'];edge=auth&~binary_erosion(auth)
for x,key,label in zip(xs,('initial_m','carved_m','height_m'),('1. Initial scalar-conditioned field','2. After geometric dissection','3. After drainage conditioning')):
    pic=RD.render(arr[key],.05,exag=2,shade_transfer=(0.,1.));pic[edge]=[225,30,155];panel(pic,x,175,label)
delta=arr['conditioning_delta_m'];mx=float(delta.max());t=delta/mx
cols=np.array([[255,255,240],[250,195,100],[180,65,45],[65,10,80]],float)
pic=np.stack([np.interp(t,[0,.15,.5,1],cols[:,k]) for k in range(3)],axis=-1).astype('uint8')
panel(pic,xs[0],1110,'4. Complete filling correction (m)')
rec=arr['receiver'].ravel();z=arr['height_m'];acc=np.ones(z.size)
for cell in np.argsort(-z.ravel()):
    if rec[cell]>=0:acc[rec[cell]]+=acc[cell]
channel=acc.reshape(z.shape)*.0025>=.1
pic=np.full(z.shape+(3,),245,np.uint8);pic[channel]=[30,90,180];pic[edge]=[225,30,155]
m=arr['measurement_mask'];pic[m&~binary_erosion(m)]=[30,30,30];pic[arr['outlets']]=[10,200,220]
panel(pic,xs[1],1110,'5. Raw drainage and fixed controls')
y=1120;x=xs[2]
text(x,y,'What this review establishes');y+=45
for paragraph in (
    'This is a complete manufactured fixture. No Earth or Cearoi geographic locator or latitude/longitude applies.',
    'All 1,274 fixed cells and the prescribed channel remain exact. Every raw flow path reaches the receiving boundary.',
    'Magenta: prescribed fixed channel. Blue: raw channels above 0.1 km2 contributing area. Cyan: receiving boundary. Black: measurement boundary.',
    'Inspect whether carving and filling retain organized rolling terrain. Range overlap alone does not establish realistic morphology.'):
    y=wrap(x,y,paragraph)
text(x,y,'Final value / observed reference range:');y+=38
labels=('Median slope (deg)','90th slope (deg)','1 km relief (m)','Roughness exponent')
for label,row in zip(labels,s['reference_comparisons'].values()):
    lo,hi=row['bounds'];text(x,y,f"{label}: {row['value']:.3f} / {lo:.3f}-{hi:.3f}",small);y+=32
y+=20
for paragraph in ('Filling raises 4,285 cells, maximum 35.49 m. This substantial correction needs scrutiny.',
    'No calibrated physical erosion, measured novelty threshold or complete hydrology/climate/refinement cycle is established.',
    'Next real-unit work: bind the editable domain, authored course and receiving continuation against accepted geography.'):
    y=wrap(x,y,paragraph)
for i,(fraction,label) in enumerate(((0,'0'),(.15,'5.32'),(.5,'17.74'),(1,'35.49 m'))):
    x=35+i*190;col=tuple(np.rint([np.interp(fraction,[0,.15,.5,1],cols[:,k]) for k in range(3)]).astype(int))
    draw.rectangle((x,2010,x+45,2040),fill=col);text(x+53,2010,label,small)
text(870,2010,'12.8 km north-south; 12.8 km east-west.',small)
text(35,2100,'Source statistics shape new terrain; no Earth height patch or source geometry enters generation.',font)
text(35,2140,'The figure is diagnostic evidence. It does not approve generated terrain or close morphology and novelty gates.',font)
target=a.out/'REVIEW.png';page.save(target)
(a.out/'RENDER.json').write_text(json.dumps(dict(layouts=1,image_sha256=sha(target),
    candidate_report_sha256=sha(c/'REPORT.json'),renderer=sha(Path(__file__)),
    house_renderer=sha(Path(RD.__file__)),scientific_acceptance=False),indent=2)+'\n',encoding='utf-8')
