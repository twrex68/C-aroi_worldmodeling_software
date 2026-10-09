"""Extract exact physical-aspect review panels at original rendered resolution.
Review v1/v2 layout is T=460; header=50; row stride=494; image y=yb+18.
Panel boxes and source crop metadata saved, no enhancement applied.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,re
ROOT=Path(__file__).resolve().parents[3]
P=ROOT/'Review'/'overlays and ai output'/'S12_rollout_v2'
OUT=ROOT/'ChatGPT'/'s12v2 audit'/'evidence'
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',16)
records=[]
for source in sorted(P.glob('*review_crops.png')):
    name=source.stem.replace('_review_crops',''); slug,tag=name.split('_2026');tag='2026'+tag
    meta=ROOT/'v3_new_world'/'modeling'/'intermediates'/'rf1'/f'plates_review_{tag}_{slug}'/'review.json'
    data=json.loads(meta.read_text(encoding='utf-8'))
    im=Image.open(source).convert('RGB'); n=(im.height-50)//494
    for start in range(0,n,8):
        cv=Image.new('RGB',(1880,1030),'#eeeeee');d=ImageDraw.Draw(cv)
        for j,i in enumerate(range(start,min(n,start+8))):
            yb=50+i*494; box=(480,yb+18,940,yb+478)
            panel=im.crop(box); label=data['crops'][i].split('|')[0]
            x=(j%4)*470;y=(j//4)*510
            d.text((x+5,y+3),f'{slug}: row {i+1}',font=font,fill='black')
            for k in range(0,min(len(label),104),52):d.text((x+5,y+22+k//52*18),label[k:k+52],font=font,fill='black')
            cv.paste(panel,(x+5,y+55))
            records.append({'source':str(source.relative_to(ROOT)),'row_1based':i+1,'box_px':box,'crop':data['crops'][i],'output':f'visual_detail_{slug}_{start//8+1:02}.jpg'})
        out=OUT/f'visual_detail_{slug}_{start//8+1:02}.jpg'
        if out.exists():raise FileExistsError(out)
        cv.save(out,quality=96)
out=OUT/'visual_review_crop_index_v1.json'
out.write_text(json.dumps({'_meta':'visual_review_rows_v1.py; exact original rendered physical-aspect panels extracted, no new hillshade or geometry; boxes [left,top,right,bottom], right/bottom exclusive','panels':records},indent=2),encoding='utf-8')
print(len(records),'panels extracted')
