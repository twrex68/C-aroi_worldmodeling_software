"""Non-destructive audit contact sheets, original-source inventory, exact crop extraction.
All montage transforms are presentation only. No model fields are read or modified.
Python/Pillow; run from project root. Images are fit preserving aspect ratio.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import hashlib,json,math
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'ChatGPT'/'s12v2 audit'/'evidence'
OUT.mkdir(parents=True,exist_ok=True)
REF=ROOT/'Review'/'3rd party Reference images'/'topography and bathymetry'
PLATE=ROOT/'Review'/'overlays and ai output'/'S12_rollout_v2'
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
records=[]
def sourcepath(p): return '\\\\?\\'+str(p)
def pages(paths,prefix,cols=2,rows=2,cw=900,ch=720):
    for p0 in range(0,len(paths),cols*rows):
        dst=Image.new('RGB',(cols*cw,rows*ch),'#eeeeee'); d=ImageDraw.Draw(dst)
        for j,p in enumerate(paths[p0:p0+cols*rows]):
            im=Image.open(sourcepath(p)).convert('RGB'); original=im.size
            im.thumbnail((cw-18,ch-90),Image.Resampling.LANCZOS)
            x=(j%cols)*cw; y=(j//cols)*ch
            dst.paste(im,(x+(cw-im.width)//2,y+75+(ch-80-im.height)//2))
            title=f'{p0+j+1:02d} {p.name}'
            for line in range(math.ceil(len(title)/75)):
                d.text((x+8,y+5+line*22),title[line*75:(line+1)*75],fill='black',font=font)
            d.text((x+8,y+51),f'Original {original[0]} x {original[1]} px',fill='#444444',font=font)
        q=OUT/f'{prefix}_{1+p0//(cols*rows):02d}.jpg'
        if q.exists(): continue # retain earlier successful pages from interrupted v1
        dst.save(q,quality=94)
for group,paths in [('references',sorted(REF.iterdir())),('plates',sorted(PLATE.glob('*.png')))]:
    for p in paths:
        try:
            with Image.open(sourcepath(p)) as im: size=im.size
        except Exception: continue
        b=Path(sourcepath(p)).read_bytes()
        records.append({'group':group,'path':str(p.relative_to(ROOT)),'size':size,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
pages(sorted(REF.iterdir()),'visual_references',2,3,900,580)
pages(sorted(PLATE.glob('*overview.png')),'visual_overviews',2,2,1000,760)
pages(sorted(PLATE.glob('*review_crops.png')),'visual_reviews',1,2,1600,1000)
(OUT/'visual_source_inventory_v1.json').write_text(json.dumps({'_meta':'visual_contacts_v2.py; source paths, image dimensions and SHA256; diagnostic montages only; no physical fields changed; v1 interrupted by Windows long-path name, v2 completed','sources':records},indent=2),encoding='utf-8')
print(json.dumps({'source_count':len(records),'references':len(list(REF.iterdir())),'plate_count':len(list(PLATE.glob('*.png')))},indent=2))
