"""One approved exact-mask review layout, using existing fixed terrain renderer.
Physical 65 km context, paired registered imagery, scale, north and limitations.
"""
from pathlib import Path
import argparse,json,hashlib,sys,traceback,textwrap
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rpath=B/'a1_expansion_masks_20261112/out/REPORT.json';r=read(rpath);vpath=B/'a1_expansion_verify_20261112/out/REPORT.json';v=read(vpath);assert v['passed'] and v['mask_report_sha256']==sha(rpath)
assert sha(R/r['grid'])==r['grid_sha256'] and sha(R/r['mask'])==r['mask_sha256']
with np.load(R/r['grid']) as f:z=f['height_m'];photo=f['photo_rgba'];old=f['old_accepted'];old_view=f['old_view'];water=f['water']
with np.load(R/r['mask']) as f:m=f['proposed'];manual=f['manual']
terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy();edge=m&~binary_erosion(m,iterations=5);oldedge=old&~binary_erosion(old,iterations=4);viewedge=old_view&~binary_erosion(old_view,iterations=3)
for pic in (terrain,rgb):
    pic[~m&~old]=(pic[~m&~old]*.55+255*.45).astype(np.uint8);pic[water]=[55,110,195];pic[photo[3]!=255]=[225,225,225];pic[viewedge]=[90,90,90];pic[oldedge]=[0,155,180];pic[edge]=[210,0,130]
page=Image.new('RGB',(2320,1360),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('arial.ttf',25);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',34)
d.text((24,18),'Kansas source expansion | exact exclusion-mask review | Earth evidence',font=title,fill='black')
d.text((24,66),f'Proposed addition {r["proposed_area_km2"]:,.6f} km2 | same source, eight examples remain eight | no terrain fit',font=font,fill='black')
d.text((24,106),'Centre 39.5000 N, 100.5000 W | 65 x 65 km context, north up | retained 25 m DTM for a 50 m target',font=small,fill='black')
size=920;top=185
for left,pic,labeltext in [(24,terrain,'Bare-earth DTM | fixed light 315/45, vertical exaggeration x2'),(984,rgb,'NASA Landsat WELD 2000 | historical 30 m context')]:
    d.text((left,151),labeltext,font=small,fill='black');page.paste(Image.fromarray(pic).resize((size,size),Image.Resampling.LANCZOS),(left,top));d.rectangle((left,top,left+size,top+size),outline='black',width=2)
    for km in [-30,-20,-10,0,10,20,30]:
        px=left+round((km+32.5)/65*size);d.line((px,top+size,px,top+size+9),fill='black',width=2);d.text((px-15,top+size+12),str(km),font=small,fill='black')
    sy=top+size+60;length=round(10/65*size);d.line((left,sy,left+length,sy),fill='black',width=5);d.text((left+length+12,sy-13),'10 km',font=small,fill='black');d.text((left+470,sy-13),'Ticks: km east of centre',font=small,fill='black')
    d.rectangle((left+size-70,top+10,left+size-10,top+90),fill='white');d.text((left+size-47,top+15),'N',font=small,fill='black');d.line((left+size-40,top+75,left+size-40,top+45),fill='black',width=3);d.polygon([(left+size-40,top+40),(left+size-48,top+52),(left+size-32,top+52)],fill='black')
notes=[('MAGENTA','Proposed outer strips. Exact saved mask awaits confirmation.'),('CYAN','Previously accepted Kansas support, unchanged. Grey line: old 50 km view.'),('BLUE / PALE','Mapped water excluded. Pale: held terrain. Grey fill: outside retained imagery.'),('SOURCE','USGS 3DEP n40w101, release 20260325; NAVD88; public domain. Export sampling 16.86-16.92 m.'),('SCREEN','Broad valley-floor and ambiguity cuts, mapped water +150 m, old view +100 m. Southwest expansion held.'),('LIMITS','Historical imagery; current small roads, buildings and residual vegetation not fully quantified. Local vertical accuracy uncalibrated.'),('CAPACITY',f'Safe-centre support {r["safe_centre_km2"]:.2f} km2. Actual complete-branch selection and single use still unproven.'),('IF CONFIRMED',f'Bank {r["if_confirmed_bank_km2"]:.2f} km2; USGS {r["if_confirmed_usgs_percent"]:.2f}%. Source-mask acceptance only.')]
y=150
for heading,body in notes:
    d.text((1940,y),heading,font=font,fill='black');y+=35
    for line in textwrap.wrap(body,29):d.text((1940,y),line,font=small,fill='black');y+=26
    y+=18
assert y<1320
d.text((24,1230),'Review: confirm the magenta addition and its recorded limitations? Existing source masks and all terrain approvals remain intact.',font=font,fill='black')
d.text((24,1270),'Cultivated rolling relief is retained; broad flat/engineered contexts are cut. No calibrated DSM weights, composition or fitting.',font=small,fill='black')
d.text((24,1307),'Full proposed footprint is visible in both panels. Uncovered outer parts of the approved 65 km expansion remain held.',font=small,fill='black')
p=O/'confirm_kansas_expansion.png';page.save(p)
result=dict(status='EXACT_MASK_CONFIRMATION_PENDING',plate=str(p.relative_to(R)),plate_sha256=sha(p),dimensions=list(page.size),mask=r['mask'],mask_sha256=r['mask_sha256'],grid=r['grid'],grid_sha256=r['grid_sha256'],proposal_report_sha256=sha(rpath),independent_verification_sha256=sha(vpath),proposed_area_km2=r['proposed_area_km2'],layouts=1,newly_admitted_km2=0,terrain_attempts=0,renderer_sha256=sha(Path(RD.__file__)),limitations=r['limitations'])
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
