"""Two authorized R117 layouts, reusing house rendering and registered masks."""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import rasterio
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
report=read(B/'spain_review_masks_r2_20261111/out/REPORT.json')
verify=read(B/'spain_review_verify_20261111/out/REPORT.json'); assert verify['passed']
font=ImageFont.truetype('arial.ttf',23); title=ImageFont.truetype('arial.ttf',31)
plates=[]
for row in report['results']:
 name=row['id']; assert sha(R/row['masks'])==row['masks_sha256']
 with np.load(R/row['masks']) as f: m={k:f[k] for k in f.files}
 with np.load(R/row['cache']) as f: photo=f['photo']
 with rasterio.open(R/row['source']['path']) as ds: z=ds.read(1); t=ds.transform
 terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.))
 proposed=m['proposed_addition']; anchor=m['anchor']; edge=proposed&~binary_erosion(proposed,iterations=2)
 oldedge=anchor&~binary_erosion(anchor,iterations=3); excluded=~(proposed|anchor)
 pics=[]
 for pic in (terrain,photo):
  p=pic.copy(); p[excluded]=(p[excluded]*.35+255*.65).astype('uint8'); p[edge]=[205,0,150]; p[oldedge]=[0,170,195]; pics.append(p)
 page=Image.new('RGB',(2140,2220),'white'); d=ImageDraw.Draw(page)
 def text(x,y,s,f=font):
  assert x+d.textlength(s,font=f)<=2120,s
  d.text((x,y),s,font=f,fill='black')
 text(30,20,name+' | proposed exclusions | confirm exact mask',title)
 text(30,65,'North up; source grid 25 m, global output goal 50 m. Grey = excluded; magenta = addition; cyan = accepted.')
 layer='PNOA2013' if name=='campina_cordoba' else 'PNOA2016'
 text(30,120,'30 km context | DTM, light 315/45, x2'); text(860,120,layer+' imagery | registered to the same frame')
 yy,xx=(800,0) if name=='campina_cordoba' else (400,400)
 for x,p in zip((30,860),pics):
  page.paste(Image.fromarray(p).resize((800,800),Image.Resampling.LANCZOS),(x,160)); d.rectangle((x,160,x+800,960),outline='black')
  d.rectangle((x+xx*2/3,160+yy*2/3,x+(xx+400)*2/3,160+(yy+400)*2/3),outline='black',width=3)
  d.line((x,985,x+133,985),fill='black',width=5); text(x+145,970,'5 km')
 notes=[f"Proposed: {row['proposed_addition_km2']:.6f} km2",f"{row['components']} retained components",f"Largest: {row['largest_component_km2']:.3f} km2",'EPSG:25830, metres',f'West {t.c:.1f}',f'North {t.f:.1f}','Black box: detail below','First-coverage LiDAR DTM.','No source heights changed.','Water/works/uncertainty cut.','Prior accepted masks fixed.','No new distinct example.','Not yet admitted.']
 for k,note in enumerate(notes): text(1710,165+k*42,note)
 text(30,1080,'10 km detail | same light and height transfer'); text(860,1080,layer+' detail | same exclusion mask')
 for x,p in zip((30,860),pics):
  page.paste(Image.fromarray(p[yy:yy+400,xx:xx+400]).resize((800,800),Image.Resampling.NEAREST),(x,1120))
  d.rectangle((x,1120,x+800,1920),outline='black'); d.line((x,1945,x+160,1945),fill='black',width=5); text(x+172,1930,'2 km')
 notes=['Review limits:','Imagery dates 2013 / 2016.','Land-cover query failed.','Road extract incomplete.','Manual corridors supplement','known catalogue features.','Bright/dark cuts exclude','ambiguity, not classify it.','Minor works can remain.','Product-level datum lineage;','absolute accuracy untested.','Fragments below 1 km2 cut.','Selection losses still follow.']
 for k,note in enumerate(notes): text(1710,1120+k*42,note)
 text(30,2010,'Both proposals together: '+f"{report['proposed_addition_km2']:.6f} km2. If confirmed: {report['hypothetical_admitted_km2']:.6f} km2; deficit {report['hypothetical_shortfall_km2']:.6f} km2.")
 text(30,2050,f"Current admission stays 7,254.796875 km2; USGS 88.44%. If both confirmed: USGS {verify['hypothetical_usgs_percent']:.2f}%.")
 text(30,2090,'IGN/CNIG MDT25-cob1 2008-2015 and PNOA imagery, CC BY 4.0 scne.es. No composition or fitting.')
 text(30,2130,'Mask SHA-256: '+row['masks_sha256'])
 p=out/('confirm_'+name+'.png'); page.save(p)
 plates.append(dict(source=name,path=str(p.relative_to(R)),sha256=sha(p),dimensions=list(page.size),masks=row['masks'],masks_sha256=row['masks_sha256']))
(out/'REPORT.json').write_text(json.dumps(dict(plates=plates,layouts=2,newly_admitted_km2=0,awaiting_author_confirmation=True),indent=2)+'\n',encoding='utf-8')
