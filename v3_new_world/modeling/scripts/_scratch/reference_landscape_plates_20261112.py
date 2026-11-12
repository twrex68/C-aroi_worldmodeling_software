"""Two bounded source-context review layouts using the existing house renderer.
REUSE CHECK: lossless verified packages and common house lighting. Context
outside historical fitting masks stays unclassified, never newly admitted.
"""
from pathlib import Path
import argparse, hashlib, json, sys, traceback
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import binary_erosion
import cearoi_render_v2 as RD
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
rp=B/'lc12/out/REPORT.json';vp=B/'lv12/out/REPORT.json';report=read(rp);verify=read(vp)
assert verify['passed'] and verify['producer_report_sha256']==sha(rp)
font=ImageFont.truetype('arial.ttf',23);small=ImageFont.truetype('arial.ttf',21);title=ImageFont.truetype('arial.ttf',34)
names={'nz_southland_downs':'Southland, New Zealand','uruguay_lomadas':'Lomadas, Uruguay',
       'campina_cordoba':'Campina de Cordoba, Spain','campina_guadalete':'Campina del Guadalete, Spain'}
notes={
 'nz_southland_downs':['DTM native 1 m; retained 25 m.','NZVD2016, council delivery.','WELD 2000 imagery: 30 m.','Mixed hills, downlands and alluvial terrain.','Hokonui hills are not relabeled A1.','Yellow: southern 20 km review focus, mixed context.','Modern land-cover screening and district/context labels still needed.'],
 'uruguay_lomadas':['DTM native 2.5 m; retained 25 m.','EGM2008 product lineage.','2017-2018 aerial imagery.','Gaps remain missing. No height filling.','Largest fully observed rectangle on 1 km lattice: 495 km2.','An irregular landscape may still qualify; connected area alone does not prove enough context.','Works, ponds and plantations remain under review.'],
 'campina_cordoba':['LiDAR DTM, retained 25 m.','Integer-metre delivery.','PNOA2013 imagery.','Exact source-grid join; no interpolation.','Cultivation, orchards and settlements need distinct roles.','Local absolute accuracy unmeasured; product datum lineage only.','One landscape, not several examples.'],
 'campina_guadalete':['LiDAR DTM, retained 25 m.','Integer-metre delivery.','PNOA2016 imagery.','Exact source-grid join; no interpolation.','Floodplain, reservoirs and altered drainage need distinct roles.','Zero/negative source heights are not automatically water.','Spanish pair: geographic independence still needs review.']}
plates=[]
for number,indices in enumerate(((0,1),(2,3)),1):
    page=Image.new('RGB',(2400,2860),'white');d=ImageDraw.Draw(page)
    def text(x,y,s,f=font):
        assert x+d.textlength(s,font=f)<=2375,(x,s)
        d.text((x,y),s,font=f,fill=(20,25,30))
    def wrap(x,y,s,width=300):
        line=''
        for word in s.split():
            trial=(line+' '+word).strip()
            if d.textlength(trial,font=small)>width:
                text(x,y,line,small);y+=27;line=word
            else:line=trial
        if line:text(x,y,line,small);y+=27
        return y+12
    text(30,22,'Representative landscapes | context review, not sample qualification',title)
    text(30,72,'Cyan outlines = historical fitting masks. Surrounding terrain is unclassified context, not newly admitted A1.')
    text(30,110,'North up. Native source coordinates. Common shaded relief: light 315/45, x2; fixed transfer 0 to 1.')
    for slot,index in enumerate(indices):
        r=report['sources'][index];p=R/r['path'];assert sha(p)==r['sha256']
        with np.load(p) as f:a={k:f[k] for k in f.files}
        base=170+slot*1270;h,w=a['height_m'].shape;scale=min(980/w,980/h);dw,dh=round(w*scale),round(h*scale)
        text(30,base,names[r['id']],title)
        text(30,base+48,f"Numeric coverage {r['numeric_km2']:,.3f} km2 | image-supported {r['image_supported_numeric_km2']:,.3f} km2 | old fitting mask {r['historical_mask_in_frame_km2']:,.3f} km2")
        text(30,base+87,'Retained DTM | common height tint');text(1060,base+87,r['imagery'])
        safe=binary_erosion(a['valid'],np.ones((3,3),bool));z=np.where(a['valid'],a['height_m'],0)
        terrain=RD.render(z,.025,exag=2,shade_transfer=(0.,1.));terrain[~safe]=[190,190,190]
        photo=a['photo'].copy();photo[~a['image_coverage']]=[190,190,190]
        edge=a['historical_fit_mask']&~binary_erosion(a['historical_fit_mask'],iterations=3)
        for x,pic in zip((30,1060),(terrain,photo)):
            pic[edge]=[0,220,235];y=base+125
            page.paste(Image.fromarray(pic).resize((dw,dh),Image.Resampling.LANCZOS),(x,y));d.rectangle((x,y,x+dw,y+dh),outline='black',width=2)
            focus=r['focus_bbox_yxyx']
            if focus:
                y0,y1,x0,x1=focus;d.rectangle((x+x0*scale,y+y0*scale,x+x1*scale-1,y+y1*scale-1),outline=(240,175,0),width=3)
            bar=round(10000/25*scale);d.line((x,y+dh+22,x+bar,y+dh+22),fill='black',width=5)
            text(x+bar+12,y+dh+7,'10 km')
        yy=base+125
        for note in notes[r['id']]:yy=wrap(2080,yy,note)
        b=r['bbox_wgs84'];yy=wrap(2080,yy,f"Bounds W/S/E/N: {b[0]:.4f}, {b[1]:.4f}, {b[2]:.4f}, {b[3]:.4f}")
        yy=wrap(2080,yy,'Grey relief: missing source plus 1-cell display collar. Grey image: missing imagery.')
        assert yy<base+1160,yy
        text(30,base+1165,'Package SHA-256: '+r['sha256'],small)
        text(30,base+1200,'Areas above are source-grid areas; numeric coverage includes unclassified terrain and possible water or modifications.',small)
    text(30,2740,'No new heights, source masks, terrain placement or district-carver output. These views support landscape-role review.',font)
    attribution='Sources: Environment Southland / LINZ, NASA WELD; IDE Uruguay national DTM and orthophotos.' if number==1 else 'Sources: IGN/CNIG MDT25-cob1 and PNOA imagery, CC BY 4.0 scne.es.'
    text(30,2780,attribution,small);text(30,2815,'Evidence: REFERENCE_LANDSCAPE_CONTEXT_2026-11-12.md | Original source and image identities remain pinned.',small)
    p=O/f'review_landscape_context_{number}.png';page.save(p)
    plates.append(dict(path=p.relative_to(R).as_posix(),sha256=sha(p),sources=[report['sources'][i]['id'] for i in indices],dimensions=list(page.size)))
    (O/'REPORT.json').write_text(json.dumps(dict(plates=plates,layouts=len(plates),package_report_sha256=sha(rp),verification_sha256=sha(vp),new_admission_km2=0,review_kind='landscape roles and context, not source-mask confirmation'),indent=2)+'\n',encoding='utf-8')
