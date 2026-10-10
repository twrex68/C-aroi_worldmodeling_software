"""Native falls-site inspection before proposing its physical connection."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_relief_survey_v1.json'

def worker(report):
    receipt=load_json(PKG/'evidence/carrand_relief_survey_v1.work/worker.json')
    src=PKG/'evidence/carrand_relief_survey_v1.work/northern_source_view.npz'
    if file_identity(src)!=receipt['artifacts'][src.name]: raise ValueError('Source identity')
    with np.load(src,allow_pickle=False) as a:
        cut=(slice(1480-1180,1640-1180),slice(4500-3400,4660-3400))
        land=a['land_final'][cut]; water=a['water_feature_id'][cut]; z=a['baseline_z'][cut]
    rgb=np.empty((*land.shape,3),np.uint8); rgb[:]=(166,204,226)
    shade=np.clip(232-z/16,100,232).astype(np.uint8)
    for k,offset in enumerate((0,-4,-18)): rgb[:,:,k][land>0]=(shade.astype(int)+offset).clip(0,255)[land>0]
    rgb[water==5]=(238,171,56)
    im=Image.new('RGB',(1000,1000),'white'); im.paste(Image.fromarray(rgb).resize((800,800)),(100,100)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17); title=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',25)
    def xy(y,x): return (100+(x-4500)*5,100+(y-1480)*5)
    b=receipt['falls']['registered_bbox']; d.rectangle((*xy(b['y0'],b['x0']),*xy(b['y1'],b['x1'])),outline='red',width=3)
    d.line([xy(*p['native_yx']) for p in receipt['falls']['old_course_points']],fill=(140,0,100),width=3)
    for y in range(1480,1641,20): d.text((45,100+(y-1480)*5-8),str(y),font=f,fill='black')
    for x in range(4500,4661,20): d.text((100+(x-4500)*5-20,77),str(x),font=f,fill='black')
    for y in range(1500,1621,10):
        for x in range(4520,4641,10):
            u,v=xy(y,x); d.ellipse((u-1,v-1,u+1,v+1),fill=(30,30,30))
    d.text((100,20),'R138 site | native F80 source inspection',font=title,fill='black')
    d.text((100,927),'Gold: freshwater connector. Blue: sea. Brown: land. Red: accepted site.',font=f,fill='black')
    d.text((100,954),'Purple: inherited placeholder line (not a valid freshwater-to-sea course).',font=f,fill='black')
    out=report.with_name('OUTLET_SOURCE_INSPECTION_v1.png'); im.save(out)
    rows=[]
    for y in range(1540,1611,5):
        rows.append({'y':y,'x_start':4540,'x_step':5,'classes':''.join('W' if water[y-1480,x-4500]==5 else 'L' if land[y-1480,x-4500] else '.' for x in range(4540,4631,5))})
    write_new_json(report,dict(passed=True,_meta='Unchanged F80 source context; no design adoption',source_identity=file_identity(src),rows=rows,artifacts={out.name:file_identity(out)}))

if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker))
