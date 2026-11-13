"""One authorized R117 review page; partial masks are visibly held."""
import argparse,hashlib,json,sys,traceback,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion,maximum_filter,minimum_filter
from cearoi_render_v2 import render,hypso_tint
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
D=a.root/'ChatGPT/world_model/evidence/cq13';P=D/'masks_final_r1/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
r=read(P/'REPORT.json');v=read(D/'verify_r2/out/VERIFY.json');assert v['passed'] and v['review_mask_sha256']==sha(P/'REVIEW_MASKS.npz')
ctl=read(D/'CONTROL.json');assert ctl['layout_permit']['state']=='unclaimed'
with np.load(P/'REVIEW_MASKS.npz') as q:data={k:q[k] for k in q.files}
study=data['study'];lab=data['role'];z=data['height_m'];boundary=study&~binary_erosion(study)
font_path='C:/Windows/Fonts/arial.ttf';fonts={n:ImageFont.truetype(font_path,n) for n in (20,22,24,26,28,32,42,48)}
im=Image.new('RGB',(3600,2600),'#f4f1e9');draw=ImageDraw.Draw(im);checks=[]
def line(s,x,y,n=26,color='#20313a',width=None):
    b=draw.textbbox((x,y),s,font=fonts[n]);assert b[0]>=0 and b[2]<3600 and b[3]<2600,(s,b)
    if width:assert b[2]-b[0]<=width,(s,b,width)
    draw.text((x,y),s,font=fonts[n],fill=color);checks.append([s,b])
def wrap(s,x,y,width=1310,n=26,gap=35):
    current=''
    for word in s.split():
        test=(current+' '+word).strip()
        if current and draw.textlength(test,font=fonts[n])>width:
            line(current,x,y,n,width=width);y+=gap;current=word
        else:current=test
    if current:line(current,x,y,n,width=width);y+=gap
    return y
line('CANTERBURY | Mountain-front and fan qualification',40,25,48)
line('13 Nov 2026 | D02-front + D11 | Retained Earth reference evidence | NO QUALIFIED EXAMPLE ADDED',42,90,28)
base=render(np.where(np.isfinite(z),z,0),.05,exag=2.,shade_transfer=(0.,1.))
base[lab==6]=(150,196,222)
valid=minimum_filter(study,size=3,mode='constant',cval=0).astype(bool);base[~valid]=(216,218,221)
rgb=data['overview_rgba'][:3].transpose(1,2,0).copy();rgb[~study]=(216,218,221)
colors={0:(216,218,221),1:(236,163,57),2:(159,144,169),3:(218,213,155),4:(146,182,171),5:(171,91,83),6:(111,172,209),7:(195,195,195),8:(204,166,130),9:(230,238,248)}
roles=np.zeros((*study.shape,3),np.uint8)
for k,color in colors.items():roles[lab==k]=color
roles[~study]=colors[0]
roles[maximum_filter(data['reverse_thrust_lines'],size=2)&study]=(185,25,40)
roles[maximum_filter(data['fold_lines'],size=2)&study]=(15,92,100)
holds=base.copy()
for key,col in [('mapped_edge',(240,221,95)),('mapped_process_hold',(65,124,176)),('occluded_review_hold',(102,107,111)),('visible_works_hold',(214,75,63)),('unresolved_parent_hold',(192,35,148))]:
    m=data[key];holds[m]=(.3*holds[m]+.7*np.array(col)).astype(np.uint8)
panels=[(base,40,210,'A  Unchanged terrain | 50 m block means'),(rgb,1100,210,'B  LINZ Jan-Apr 2024 imagery | overview'),(roles,40,1320,'C  Mapped roles and structural evidence'),(holds,1100,1320,'D  Partial exclusions and unresolved support')]
for arr,x,y,title in panels:
    arr=arr.copy();arr[boundary]=(190,35,140)
    line(title,x,y-44,28,width=1000)
    im.paste(Image.fromarray(arr).resize((1000,1000),Image.Resampling.NEAREST),(x,y))
    draw.rectangle((x,y,x+1000,y+1000),outline='#405056',width=2)
    draw.rectangle((x+12,y+925,x+255,y+987),fill='white')
    draw.line((x+30,y+968,x+30+10000/52,y+968),fill='black',width=5)
    line('10 km grid',x+25,y+932,22)
    draw.rectangle((x+895,y+14,x+985,y+100),fill='white');line('grid N',x+905,y+18,22)
    draw.line((x+940,y+87,x+940,y+55),fill='black',width=3)
    draw.polygon([(x+940,y+47),(x+934,y+60),(x+946,y+60)],fill='black')
# Small geographic context inset from the previously retained locator asset.
locp=a.root/'ChatGPT/world_model/evidence/ncr13/locator_r1/out/raw_gis_assets.zip'
assert sha(locp)=='345f65f36245b4535b8aca90665f91e40f34ce9ed185f8dcd694c245504a470e'
with zipfile.ZipFile(locp) as archive:land=json.loads(archive.read('natural_earth_land_110m.raw'))
loc=Image.new('RGB',(560,370),'#dce9ef');ld=ImageDraw.Draw(loc)
def xy(lon,lat):return ((lon-164)/16*560,(-32-lat)/16*370)
for f in land['features']:
    g=f['geometry'];ps=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    for p in ps:
        if not any(160<x<185 and -52<y<-28 for x,y,*_ in p[0]):continue
        ld.polygon([xy(x,y) for x,y,*_ in p[0]],fill='#bcccb8',outline='#7f9686')
px,py=xy(171.65,-43.55);ld.ellipse((px-7,py-7,px+7,py+7),fill='#bd2588')
im.paste(loc,(2200,205));line('New Zealand locator',2200,165,28)
y=wrap('Canterbury foothills\n43.55 S, 171.65 E',2790,235,740,28,39)
y=wrap('Magenta: unchanged study boundary. 2,493.0225 projected km2 of complete 50 m numeric support.',2790,y+20,740)
wrap('Locator: Natural Earth 1:110m, geographic context only.',2790,y+20,740,22,30)
y=620;line('ROLES IN PANEL C',2200,y,32);y+=55
legend=[(1,'Fan candidate'),(2,'Bedrock context; not a D02 core'),(3,'Alluvial / terrace / plain / lake deposits'),(4,'Ancient glacial deposits / outwash context'),(8,'Slope / scree / colluvium context'),(5,'Mass movement'),(6,'Mapped water')]
for code,text in legend:
    draw.rectangle((2200,y+4,2227,y+27),fill=colors[code]);line(text,2245,y,26,width=1270);y+=38
y=wrap('Red lines: mapped reverse/thrust faults. Teal: folds. Line positions retain categorical accuracy; no local metric error bound has been established.',2200,y+10)
y=wrap('Panel D: blue process holds; red settlement enclosure; gray forest/shadow review holds; yellow mapped contacts; magenta unresolved BY22 survey edge. Overlaps count once.',2200,y+10)
y+=20;line('MEASURED RESULT',2200,y,32);y+=54
fan=next(x for x in r['roles'] if x['code']==1);bed=next(x for x in r['roles'] if x['code']==2)
y=wrap(f"Fan mapped interior: {fan['mapped_interior_km2']:.2f} km2; {fan['remaining_after_known_holds_km2']:.4f} km2 after known holds. Fan apex/toe and complete works screening remain open.",2200,y)
y=wrap(f"Bedrock mapped interior: {bed['mapped_interior_km2']:.2f} km2; {bed['remaining_after_known_holds_km2']:.4f} km2 after known holds. Mapped contraction supports the setting, not a delineated D02 core.",2200,y+12)
y=wrap('Combined partial holds: 477.35 km2. The remaining 2,015.6725 km2 is unqualified candidate/context, not admitted area.',2200,y+12)
y=wrap('571/584 frozen survey items verified; 13 unresolved items affect at most 0.4675 km2. Six possible survey collections intersect; overlaps do not identify the actual source of each elevation pixel.',2200,y+12)
y+=20;line('SOURCE USE AND REMAINING GATES',2200,y,32);y+=54
y=wrap('Retained 25 m ground DEM from a 16 m overview of LINZ 1 m LiDAR; 50 m analysis. NZVD2016 product attribution. Local absolute error, seam uncertainty and survey priority remain uncalibrated.',2200,y)
y=wrap('Dated image: 0.2 m source, 12.8 m overview, retained at 25 m. It does not resolve every road, embankment, quarry, irrigation work or forest-floor disturbance.',2200,y+12)
y=wrap('GNS regional geology is role evidence, not a 50 m boundary survey. Ancient till/outwash is not active ice; incidental mention of fans in scree descriptions is not fan core.',2200,y+12)
y=wrap('Qualified examples: 0 added. No weights, erosion calibration, terrain generation or bank completion. Full Lishan/Palantine plate remains held.',2200,y+12,n=28,gap=38)
assert y<2410,y
line('House absolute-height tint; light 315/45; 2x shading; fixed transfer 0-1. No terrain height changes.',40,2355,24,width=2100)
gradient=hypso_tint(np.linspace(0,2400,600)[None,:]).astype(np.uint8)
im.paste(Image.fromarray(np.repeat(gradient,25,axis=0)),(40,2405))
for x,label in [(40,'0'),(240,'800'),(440,'1,600'),(640,'2,400 m')]:line(label,x,2434,20)
line('Sources: LINZ / Environment Canterbury, CC BY 4.0; GNS Science regional geology, CC BY 3.0 NZ.',40,2495,24)
line('Screening enclosures are conservative holds, not surveyed feature boundaries. Standing content acceptance does not close unmet qualification gates.',40,2535,24)
permit=ctl['layout_permit'];permit.update(state='claimed',output=str(a.out/'review_canterbury_qualification.png'))
save(D/'CONTROL.json',ctl)
path=a.out/'review_canterbury_qualification.png';assert not path.exists();im.save(path)
assert Image.open(path).size==(3600,2600)
permit.update(state='saved',sha256=sha(path));save(D/'CONTROL.json',ctl)
save(a.out/'LAYOUT.json',dict(path=path.relative_to(a.root).as_posix(),sha256=sha(path),width=3600,height=2600,text_boxes_checked=len(checks),text_boxes=checks,
    review_mask_sha256=sha(P/'REVIEW_MASKS.npz'),renderer_sha256=sha(a.root/'v3_new_world/modeling/scripts/cearoi_render_v2.py'),font_sha256=sha(Path(font_path)),
    new_layouts=1,qualified_examples=0,visual_inspection_pending=True))
