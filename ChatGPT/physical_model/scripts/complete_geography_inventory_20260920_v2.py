"""Preserve existing reference IDs and include Windows long-path images."""
import hashlib
import json
import os
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT/'Review/3rd party Reference images'
OUT = ROOT/'ChatGPT/physical_model/outputs/reference_classification_20260920_01'
prior = json.loads((OUT/'reference_inventory_v1.json').read_text(encoding='utf-8'))
def access(path):
    return Path('\\\\?\\'+str(path.absolute())) if os.name == 'nt' else path
ext = {'.jpg','.jpeg','.png','.avif','.webp','.tif','.tiff','.bmp'}
found = []
for folder, dirs, names in os.walk(access(SOURCE)):
    for name in names:
        if Path(name).suffix.lower() in ext:
            long_path = Path(folder)/name
            relative = long_path.relative_to(access(SOURCE)).as_posix()
            found.append(relative)
known = {item['relative_path'] for item in prior['references']}
added = []
for relative in sorted(set(found)-known, key=str.casefold):
    path = SOURCE/relative
    with Image.open(access(path)) as im:
        width,height = ImageOps.exif_transpose(im).size
    rid = f"REF-{len(prior['references'])+len(added)+1:03d}"
    record = {'id':rid,'relative_path':relative,'absolute_path':path.as_posix(),
        'width':width,'height':height,'bytes':access(path).stat().st_size,
        'sha256':hashlib.sha256(access(path).read_bytes()).hexdigest(),
        'prior_bathymetry_id':None,'contact_sheet':'contact_supplement_v2.jpg'}
    added.append(record)
tiles=[]
for item in added:
    with Image.open(access(Path(item['absolute_path']))) as im:
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((990,680))
        tile=Image.new('RGB',(1024,800),'#f1eee7')
        tile.paste(im,((1024-im.width)//2,(700-im.height)//2))
        draw=ImageDraw.Draw(tile)
        draw.text((12,710),item['id'],fill='black')
        for row,line in enumerate(textwrap.wrap(item['relative_path'],width=145)):
            draw.text((12,730+row*15),line,fill='black')
        tiles.append(tile)
if tiles:
    sheet=Image.new('RGB',(1024,800*len(tiles)),'#f1eee7')
    for i,tile in enumerate(tiles): sheet.paste(tile,(0,i*800))
    with (OUT/'contact_supplement_v2.jpg').open('xb') as stream:
        sheet.save(stream,format='JPEG',quality=94)
prior['references'].extend(added)
prior['_meta']['completion_utc']=datetime.now(timezone.utc).isoformat()
prior['_meta']['completion_producer']=Path(__file__).name
prior['_meta']['long_path_note']='Extended Windows paths prevent silently omitting a long filename; initial inventory retained.'
with (OUT/'reference_inventory_v2.json').open('x',encoding='utf-8') as stream:
    json.dump(prior,stream,indent=2,ensure_ascii=False)
print(json.dumps({'count':len(prior['references']),'added':added,'missing_prior':sorted(known-set(found))},indent=2,ensure_ascii=False))
