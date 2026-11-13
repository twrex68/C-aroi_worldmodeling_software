"""One comparison layout from retained arrays, using the existing house renderer.
REUSE CHECK: prior component plate, Pillow, cearoi_render_v2 and raw receivers.
No regeneration, per-panel normalization, smoothing or invented locator.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
def saved(path):
    state=read(path/'REPORT.json');entry=read(path/'journal/commit-000001.json')
    blob=path/'journal'/entry['blob']['path'];assert sha(blob)==entry['blob']['sha256']
    with np.load(blob,allow_pickle=False) as f:arrays={k:f[k] for k in f.files}
    return state,arrays
old,oa=saved(B/'dcr12/candidate_r4/out');c=B/'dcr12/candidate_r6/out';s,arr=saved(c)
v=read(B/'dcr12/verify_r4/out/REPORT.json')
assert v['verification_passed'] and v['candidate_drainage_pass'] and v['candidate_report_sha256']==sha(c/'REPORT.json')
page=Image.new('RGB',(2520,2450),'white');draw=ImageDraw.Draw(page)
font=ImageFont.truetype('arial.ttf',25);small=ImageFont.truetype('arial.ttf',23);title=ImageFont.truetype('arial.ttf',37)
def text(x,y,value,f=font):
    assert x+draw.textlength(value,font=f)<2500,(x,value)
    assert y+f.size<page.height
    draw.text((x,y),value,font=f,fill=(20,25,30))
def panel(pic,x,y,label):
    text(x,y,label);y+=45
    page.paste(Image.fromarray(pic).resize((768,768),Image.Resampling.NEAREST),(x,y))
    draw.rectangle((x,y,x+768,y+768),outline=(60,60,60),width=2)
    for km in (0,6.4,12.8):
        px=x+km/12.8*768;draw.line((px,y+768,px,y+775),fill='black',width=2)
        text(px-(55 if km==12.8 else 0),y+779,str(km),small)
    text(x+280,y+812,'Local east (km)',small)
    draw.rectangle((x+28,y+708,x+180,y+752),fill='white')
    draw.line((x+43,y+740,x+163,y+740),fill='black',width=4);text(x+72,y+710,'2 km',small)
def terrain(a,key):
    pic=RD.render(a[key],.05,exag=2,shade_transfer=(0.,1.))
    pic[a['authored_fixed']]=[225,30,155]
    return pic
def drainage(a):
    z=a['height_m'];rec=a['receiver'].ravel();acc=np.ones(z.size)
    for cell in np.argsort(-z.ravel()):
        if rec[cell]>=0:acc[rec[cell]]+=acc[cell]
    pic=np.full(z.shape+(3,),245,np.uint8)
    pic[acc.reshape(z.shape)*.0025>=.1]=[30,90,180]
    pic[a['authored_fixed']]=[225,30,155];pic[a['outlets']]=[10,200,220]
    m=a['measurement_mask'];pic[m&~binary_erosion(m)]=[30,30,30]
    return pic
text(35,25,'A1 carver: held global reduction and local receiving-height bound',title)
text(35,80,'Manufactured 12.8 x 12.8 km domain at 50 m | NOT Lishan/Palantine | Morphology under review')
text(35,120,'Same seed and fixed controls; common house tint/light, 2x shading exaggeration; no smoothing. North is up.',small)
xs=(35,870,1705)
panel(terrain(oa,'height_m'),xs[0],175,'1. Global reduction (held)')
panel(terrain(arr,'initial_m'),xs[1],175,'2. Local-bound initialization')
panel(terrain(arr,'height_m'),xs[2],175,'3. Local-bound final surface')
panel(drainage(oa),xs[0],1080,'4. Held parallel drainage')
panel(drainage(arr),xs[1],1080,'5. Local-bound raw drainage')
cut=-arr['conditioning_delta_m'];mx=float(cut.max());t=cut/mx
cols=np.array([[255,255,240],[250,195,100],[180,65,45],[65,10,80]],float)
pic=np.stack([np.interp(t,[0,.15,.5,1],cols[:,k]) for k in range(3)],axis=-1).astype('uint8')
panel(pic,xs[2],1080,'6. Additional connectivity cut (m)')
for i,fraction in enumerate((0,.15,.5,1)):
    x=1705+i*190;col=tuple(np.rint([np.interp(fraction,[0,.15,.5,1],cols[:,k]) for k in range(3)]).astype(int))
    draw.rectangle((x,1975,x+35,2005),fill=col);text(x+43,1975,f'{fraction*mx:.2f}',small)
text(35,1975,'Blue: raw channels >=0.1 km2 contributing area. Magenta: fixed channel. Cyan: outlets.',small)
text(35,2020,'Black: measurement boundary. Full local domain shown; no Earth/Cearoi geographic locator applies.',small)
text(35,2065,'New: zero pits; every raw route reaches the boundary; all 1,274 fixed cells exact; no raising.',font)
text(35,2110,'Connectivity cuts: 6,414 cells, maximum 11.19 m. Edges dropping <=1 mm: held 122; new 257.',font)
text(35,2155,'Same requested seed relief; perturbation RMS retained: held 17.55%, new 91.15%.',font)
labels=('Median slope','90th slope','1 km relief','Roughness exponent')
for i,(label,row) in enumerate(zip(labels,s['reference_comparisons'].values())):
    lo,hi=row['bounds'];text(35+(i%2)*1230,2200+(i//2)*40,f"{label}: {row['value']:.3f}; reference {lo:.3f}-{hi:.3f}",small)
text(35,2285,'Local bound adjusts negative initial excursions upward: max 28.20 m, mean 0.93 m across free cells.',small)
text(35,2320,'This initialization adjustment is separate from final connectivity cutting, which raises no cells.',small)
text(35,2355,'Drainage and range checks do not prove morphology, novelty or calibrated physical erosion.',small)
text(35,2390,'No Earth height patches consumed. Real-unit domain, authored course and receiving continuation remain unbound.',small)
target=O/'REVIEW.png';page.save(target)
(O/'RENDER.json').write_text(json.dumps(dict(layouts=1,image_sha256=sha(target),candidate_report_sha256=sha(c/'REPORT.json'),
    renderer=sha(Path(__file__)),house_renderer=sha(Path(RD.__file__)),scientific_acceptance=False),indent=2)+'\n',encoding='utf-8')
