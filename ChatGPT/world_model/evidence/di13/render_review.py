"""One authorized R117 source review, adapted from cq13/render_review.py; no terrain generation."""
import argparse,hashlib,json,sys,traceback,zipfile
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from cearoi_render_v2 import render,hypso_tint
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();save=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
rep=read(D/'masks_r1/out/REPORT.json');ver=read(D/'verify_r1/out/VERIFY.json');assert ver['passed'] and ver['review_grid_sha256']==sha(D/'masks_r1/out/REVIEW.npz');ctl=read(D/'CONTROL.json');assert ctl['layout_permit']['state']=='unclaimed'
with np.load(D/'masks_r1/out/REVIEW.npz') as f:z={k:f[k] for k in f.files}
im=Image.new('RGB',(3600,2600),'#f4f1e9');dr=ImageDraw.Draw(im);fontpath='C:/Windows/Fonts/arial.ttf';fonts={n:ImageFont.truetype(fontpath,n) for n in (20,22,24,26,28,32,48)};boxes=[]
def text(s,x,y,n=26,width=None):
 b=dr.textbbox((x,y),s,font=fonts[n]);assert b[0]>=0 and b[2]<3600 and b[3]<2600
 if width:assert b[2]-b[0]<=width,(s,b,width)
 dr.text((x,y),s,font=fonts[n],fill='#20313a');boxes.append([s,b])
def wrap(s,x,y,width=1320,n=26,gap=36):
 words=''
 for word in s.split():
  candidate=(words+' '+word).strip()
  if words and dr.textlength(candidate,font=fonts[n])>width:text(words,x,y,n,width);y+=gap;words=word
  else:words=candidate
 if words:text(words,x,y,n,width);y+=gap
 return y
text('DEATH VALLEY | Fan and mountain-front source review',40,25,48)
text('13 Nov 2026 | D11 reference candidate | Source qualification remains open | No generated terrain',42,90,28)
base=render(z['height_m'],.05,exag=2.,shade_transfer=(0.,1.));rgb=z['overview_rgba'][:,:,:3].copy();rgb[~z['imagery_complete_cell_support']]=(210,213,216)
units=z['geology_unit'];codes=read(P/'masks_r1/out/REPORT.json')['geology_unit_codes'];roles=np.full((1000,1000,3),(189,190,193),np.uint8);roles[units>0]=(170,151,130);roles[units==codes['']]=(143,153,159)
roles[z['mapped_alluvial_candidate']]=(236,167,61)
for key in ('Qp','Qps','Qpx'):roles[units==codes[key]]=(209,205,180)
roles[units==codes['Qe']]=(236,219,133);roles[units==codes['QTc']]=(175,141,119)
holds=base.copy()
for key,col in [('geology_contact_hold',(232,207,63)),('quality_hold',(184,54,166)),('toe_vegetation_hold',(49,151,139)),('visible_works_hold',(218,54,48)),('image_edge_hold',(103,111,122))]:
 m=z[key];holds[m]=(.25*holds[m]+.75*np.asarray(col)).astype('uint8')
for arr,x,y,title in [(base,40,210,'A  Verified 30 m source on the 50 m grid'),(rgb,1100,210,'B  USDA NAIP 25-26 Jun 2022 | CDFW mirror'),(roles,40,1320,'C  Mapped candidate roles and context'),(holds,1100,1320,'D  Known holds and visual profile leads')]:
 text(title,x,y-44,28,width=1000);im.paste(Image.fromarray(arr),(x,y));dr.rectangle((x,y,x+999,y+999),outline='#bc2589',width=3)
 dr.rectangle((x+12,y+925,x+255,y+988),fill='white');dr.line((x+30,y+969,x+230,y+969),fill='black',width=5);text('10 km projected',x+25,y+933,22)
 dr.rectangle((x+895,y+14,x+986,y+100),fill='white');text('grid N',x+901,y+18,22);dr.line((x+940,y+88,x+940,y+55),fill='black',width=3);dr.polygon([(x+940,y+46),(x+934,y+60),(x+946,y+60)],fill='black')
for p in rep['profile_leads']:
 points=[(1100+(pt[0]+25000)/50,1320+(25000-pt[1])/50) for pt in (p['apex_lead'],p['toe_lead'])];dr.line(points,fill='#24c4ff',width=3);x,y=points[0];dr.ellipse((x-4,y-4,x+4,y+4),fill='#05354b')
locp=R/'ChatGPT/world_model/evidence/ncr13/locator_r1/out/raw_gis_assets.zip';assert sha(locp)=='345f65f36245b4535b8aca90665f91e40f34ce9ed185f8dcd694c245504a470e'
with zipfile.ZipFile(locp) as arc:land=json.loads(arc.read('natural_earth_land_110m.raw'))
loc=Image.new('RGB',(560,370),'#dce9ef');ld=ImageDraw.Draw(loc);xy=lambda lon,lat:((lon+130)/35*560,(52-lat)/27*370)
for f in land['features']:
 g=f['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
 for poly in polys:
  if any(-135<x<-90 and 20<y<58 for x,y,*_ in poly[0]):ld.polygon([xy(x,y) for x,y,*_ in poly[0]],fill='#bcccb8',outline='#7f9686')
x,y=xy(-116.95,36.2);ld.ellipse((x-6,y-6,x+6,y+6),fill='#bc2589');im.paste(loc,(2200,205));text('Western North America locator',2200,165,28)
y=wrap('Death Valley, California | 36.20 N, 116.95 W. Unchanged 50 x 50 km study, with 65 km terrain context.',2790,230,740,28,38);wrap('Locator: Natural Earth 1:110m. Same USDA/USGS parent family; the mirror adds no independent provider diversity.',2790,y+20,740,24,33)
y=620;text('WHAT IS VERIFIED',2200,y,32);y+=55
for s in ['Four native 30 m ground-elevation tiles; all 1,000,000 study cells and 1,690,000 context cells verified at 50 m. Native terrain is unchanged.','80 dated imagery identities agree across USGS and CDFW. All 18,653,889 retained image pixels verify, including two 8 m fan-field views and a 0.6 m local detail.','The image frame misses complete support for 1,002 edge cells (2.505 km2). Gray marks this clipping; metadata alone is not image support.']:
 y=wrap(s,2200,y)+12
y+=10;text('ROLES AND PARTIAL HOLDS',2200,y,32);y+=55
for s in ['C: orange = mapped alluvial candidates; tan = other deposits; gray = unlabeled/outside-map context; pale = playa and saline deposits. Regional mapping is not a surveyed fan boundary.','D: yellow = existing contact screen; magenta = lidar confidence/snow/temporal holds; teal = uncertain vegetated/saline toes; red = observed road corridor; gray = image edge.','Blue lines are eight visual apex/toe leads. They are not qualified surface profiles or a sampled target population.']:
 y=wrap(s,2200,y)+12
y+=10;text('MEASURED SUPPORT, STILL UNQUALIFIED',2200,y,32);y+=55
for s in [f"Known partial holds: {rep['known_partial_hold_km2']:.3f} km2. Remaining landscape/context: {rep['unqualified_landscape_context_km2']:.3f} km2, not admitted area.",f"Mapped alluvial interiors after all current holds: {rep['alluvial_after_review_km2']:.3f} km2. Seven registered complete 1 km windows; no complete 4 km windows. This does not impose a new minimum fan size.",'Open: exact fan sectors/apex/toe, active-channel separation, complete works checks and source-use/uncertainty binding. The 2022 imagery predates the 2024 terrain.','No new qualified example or bank; no error weights, erosion calibration, Earth-patch seeding or terrain attempt. Full Lishan/Palantine plate remains held.']:
 y=wrap(s,2200,y)+12
assert y<2420,y
text('House absolute-height tint; light 315/45; 2x shading; fixed transfer 0-1. Negative land is not painted as water.',40,2355,24,width=2110)
grad=hypso_tint(np.linspace(-100,3400,600)[None,:]).astype('uint8');im.paste(Image.fromarray(np.repeat(grad,25,axis=0)),(40,2405))
for x,s in [(40,'-100'),(220,'1,000'),(410,'2,100'),(600,'3,400 m')]:text(s,x,2434,20)
text('Sources: USGS 3DEP / SIM3013; USDA NAIP 2022 via CDFW. Native data, response hashes and failed requests retained.',40,2495,24)
text('Source review only. Confirmed source content and scientifically qualified carver targets are separate claims.',40,2535,24)
path=a.out/'review_source_qualification.png';permit=ctl['layout_permit'];permit.update(state='claimed',output=path.relative_to(R).as_posix());save(D/'CONTROL.json',ctl);assert not path.exists();im.save(path);assert Image.open(path).size==(3600,2600);permit.update(state='saved',sha256=sha(path));save(D/'CONTROL.json',ctl)
save(a.out/'LAYOUT.json',dict(path=path.relative_to(R).as_posix(),sha256=sha(path),width=3600,height=2600,text_boxes_checked=len(boxes),text_boxes=boxes,review_mask_sha256=ver['review_grid_sha256'],renderer_sha256=sha(R/'v3_new_world/modeling/scripts/cearoi_render_v2.py'),font_sha256=sha(Path(fontpath)),new_layouts=1,qualified_examples=0,visual_inspection_pending=True))
