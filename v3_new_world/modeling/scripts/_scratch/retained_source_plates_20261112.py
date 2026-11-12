"""Two approved R117 layouts from independently verified retained sources.
REUSE CHECK: house renderer, matched source imagery, context and scale bars.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'rs12/out/REPORT.json';report=read(rp);v=read(B/'rsv12/out/REPORT.json');assert v['passed'] and v['producer_report_sha256']==sha(rp)
font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',33)
plates=[];colors={1:(220,175,65),2:(85,155,215),3:(175,125,205),4:(110,175,130)}
def load(r):
 p=R/r['path'];assert sha(p)==r['sha256']
 with np.load(p) as f:return {k:f[k] for k in f.files}
def text(x,y,s,f=font):
 assert x+d.textlength(s,font=f)<2380,(x,s)
 assert y+f.size<page.height
 d.text((x,y),s,font=f,fill=(20,25,30))
def wrap(x,y,s,width=285):
 line=''
 for word in s.split():
  trial=(line+' '+word).strip()
  if d.textlength(trial,font=small)>width:text(x,y,line,small);y+=27;line=word
  else:line=trial
 if line:text(x,y,line,small);y+=27
 return y+12
def save(name,inputs):
 p=O/name;page.save(p);plates.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),dimensions=list(page.size),inputs=inputs))
 (O/'REPORT.json').write_text(json.dumps(dict(plates=plates,layouts=len(plates),new_admission_km2=0),indent=2)+'\n',encoding='utf-8')
def maps(z,photo,role,hold,valid):
 relief=RD.render(np.where(valid,z,0),.025,exag=2,shade_transfer=(0.,1.));photo=photo.copy()
 for k,color in colors.items():m=(role==k)&valid;relief[m]=(relief[m]*.65+np.array(color)*.35).astype('uint8')
 for pic in (relief,photo):
  pic[hold]=(pic[hold]*.20+np.array([225,225,225])*.80).astype('uint8');pic[~valid]=[135,135,135]
 edge=valid&~binary_erosion(valid,np.ones((3,3),bool));relief[edge]=[135,135,135]
 return relief,photo
def panel(pic,x,y,size=(980,980),km=50):
 page.paste(Image.fromarray(pic).resize(size,Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y,x+size[0],y+size[1]),outline='black',width=2)
 length=round(size[0]*10/km);d.line((x,y+size[1]+25,x+length,y+size[1]+25),fill='black',width=5);text(x+length+14,y+size[1]+9,'10 km')

page=Image.new('RGB',(2400,2780),'white');d=ImageDraw.Draw(page)
text(30,22,'Retained Spanish landscapes | quality holds preserved',title)
text(30,72,'Gold = rolling role; blue = lowland/valley context; purple = structural role; green = mixed retained context.')
text(30,112,'Pale grey = held; dark grey = missing. Magenta outlines newly incorporated candidate cells. No new source admission.')
for index,r in enumerate(report['spanish']):
 a=load(r['package']);base=170+index*1220;label='Cordoba' if index==0 else 'Guadalete / Jerez'
 text(30,base,label+f" | candidate {r['candidate_landscape_km2']:,.3f} km2 | observed {r['numeric_km2']:,.0f} km2",title)
 text(30,base+48,f"Added candidate context: {r['added_candidate_km2']:,.6f} km2 from already-held strips. Previous exclusions remain in force.")
 text(30,base+87,'Unchanged 25 m DTM with provisional roles');text(1060,base+87,'PNOA2013' if index==0 else 'PNOA2016')
 pics=maps(a['height_m'],a['photo'],a['role'],a['review_hold'],a['valid'])
 new=a['candidate_landscape']&~a['previous_observed'];edge=new&~binary_erosion(new,iterations=2)
 for x,pic in zip((30,1060),pics):pic[edge]=[230,30,155];panel(pic,x,base+125)
 y=base+125
 for note in [f"Rolling role: {r['roles_km2']['1']:,.3f} km2. Other roles are context, not all A1.",
  f"Held: {r['held_km2']:,.3f} km2. Missing source remains blank.",
  '50 x 50 km bounding frame. Only observed cells contribute to reported area.',
  'New cells retain the saved strip masks, including conservative water, roads, works and ambiguous-ground cuts.',
  'All source heights and authoritative image pixels independently checked. No terrain resampling.',
  'Candidate exceeds the 1,000 km2 size screen. Morphology, regional independence and author review remain open.',
  'Same physical example, not an extra sample. Shared Andalusian parent region and IGN provider.',
  'Local height accuracy unmeasured. Ground-class LiDAR lineage, integer-metre delivered heights.',
  'North up, EPSG:25830. Light 315/45, x2; fixed shade transfer 0-1.']:
  y=wrap(2080,y,note)
 assert y<base+1130
 text(30,base+1150,'Package SHA-256: '+r['package']['sha256'],small)
text(30,2640,'Guadalete now exceeds the size minimum by recovering retained context, without weakening existing exclusions.',small)
text(30,2680,'Credits: IGN/CNIG MDT25-cob1 and PNOA imagery, CC BY 4.0 scne.es. Existing historical acceptance remains separate.',small)
text(30,2720,'These are reference landscapes for carvers and natural transitions, not Earth patches to paste into Cearoi.',small)
save('review_retained_spain.png',[r['package'] for r in report['spanish']])

nz=report['southland'];a=load(nz['package']);src=load(nz['source']);im=load(nz['imagery'])
page=Image.new('RGB',(2400,2160),'white');d=ImageDraw.Draw(page)
text(30,22,'Southland | rolling apron, neighboring terrain and known works',title)
text(30,72,f"Candidate landscape {nz['candidate_landscape_km2']:,.3f} km2 of 2,500 observed; {nz['held_km2']:,.3f} km2 held.")
text(30,112,'Gold = rolling-apron role; blue = lowland/transition context; purple = structural hills. Pale grey = quality hold.')
text(30,170,'Unchanged 25 m DTM with provisional terrain roles');text(1060,170,'Council aerial imagery | January-April 2023')
pics=maps(src['height_m'],im['photo'],a['role'],a['quality_hold'],src['valid'])
for x,pic in zip((30,1060),pics):panel(pic,x,215)
y=215
for note in [f"Rolling apron: {nz['roles']['1']['candidate_km2']:,.3f} km2.",f"Lowland/transition context: {nz['roles']['2']['candidate_km2']:,.3f} km2.",
 f"Structural hill context: {nz['roles']['3']['candidate_km2']:,.3f} km2.",
 'Known roads/highways: 100 m hold. River polygons: 150 m. Mapped drains, flood works and manual works: 100 m.',
 'Town points: 500 m screening radius, not surveyed urban boundaries.',
 'Six complete catalogue queries verified against returned IDs. Minor works and ponds can remain unmapped.',
 'Role boundaries are visual interpretation; separate 250 m uncertainty band retained.',
 'Native aerial product 0.25 m; delivered mosaic 13.1875 m; registered view 25 m.',
 'Source-frame north up. Light 315/45, x2; fixed shade transfer 0-1.']:
 y=wrap(2080,y,note)
assert y<1270
text(30,1310,'Southern 50 x 20 km context | same scale in both panels');text(1060,1310,'Managed pasture, lowlands and the wooded hill margin')
for x,pic in zip((30,1060),pics):panel(pic[1200:2000],x,1355,(980,392))
text(30,1840,'The rolling-apron role is not expanded to include the whole mixed landscape. Natural neighbors remain separately marked.',small)
text(30,1880,'Conservative buffers are review screens. They do not calibrate physical road widths, erosion rates or vertical accuracy.',small)
text(30,1920,'DTM: separately pinned Environment Southland LiDAR delivery, NZVD2016. Historical 180 km2 mask is unchanged.',small)
text(30,1960,'Role package SHA-256: '+nz['package']['sha256'],small)
text(30,2000,'Credits: Environment Southland imagery, LiDAR and public feature services; Aerial Surveys Ltd and LINZ lineage.',small)
text(30,2040,'Evidence: RETAINED_SOURCE_REVIEW_2026-11-12.md. Candidate for review; no newly qualified sample or bank.',small)
text(30,2080,'Independent checks: all Spanish source cells and imagery; all four million Southland mask cells; feature query identities.',small)
save('review_retained_southland.png',[nz['package'],nz['source'],nz['imagery']])
