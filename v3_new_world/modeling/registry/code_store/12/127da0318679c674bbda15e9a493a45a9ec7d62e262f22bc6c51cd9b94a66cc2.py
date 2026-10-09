"""Immutable visual inventory for the author's terrain-fidelity review; no model changes."""
from pathlib import Path
import json, sys, textwrap
from PIL import Image, ImageOps, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

OUT = ROOT / 'ChatGPT/terrain_fidelity_review_20260925/reference_review_v1'
OUT.mkdir(parents=True, exist_ok=False)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
bold = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 25)
inventory = []
def longpath(p):
    return Path(chr(92)*2 + '?' + chr(92) + str(p.resolve()))

for prefix, folder in [('T', 'topography and bathymetry'), ('H', 'Hydrology')]:
    source = ROOT / 'Review/3rd party Reference images' / folder
    files = sorted((p for p in source.iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg','.avif','.webp')), key=lambda p:p.name.lower())
    for start in range(0, len(files), 6):
        page = Image.new('RGB', (1400, 1560), '#f2efe9')
        draw = ImageDraw.Draw(page)
        draw.text((20,12), f'{folder} | {start+1}-{min(start+6,len(files))} of {len(files)}', font=bold, fill='#24313a')
        for slot, path in enumerate(files[start:start+6]):
            ref = f'{prefix}{start+slot+1:02}'
            x,y = (slot%2)*700, (slot//2)*500+55
            with Image.open(longpath(path)) as raw:
                im = ImageOps.exif_transpose(raw).convert('RGB')
                size = im.size
                im.thumbnail((680,390), Image.Resampling.LANCZOS)
                page.paste(im,(x+10+(680-im.width)//2,y+(390-im.height)//2))
            for j,line in enumerate(textwrap.wrap(f'{ref} | {path.name}', 73)):
                draw.text((x+10,y+396+20*j),line,font=font,fill='#24313a')
            inventory.append(dict(id=ref,path=path.relative_to(ROOT).as_posix(),width=size[0],height=size[1],sha256=PV.sha256(longpath(path)),contact=f'{prefix}_{start//6+1:02}.jpg'))
        page.save(OUT/f'{prefix}_{start//6+1:02}.jpg',quality=94)
report=dict(producer=Path(__file__).name,authority='Author terrain reference review request 2026-09-25; R73-1',purpose='Visual inventory only; no physical model or source changes',inputs=inventory,count=len(inventory),parameters=dict(per_page=6,cell=[700,500]),seeds={})
(OUT/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
PV.write_provenance(OUT,dict(why=dict(authority=report['authority'],reason=report['purpose'],requested_by='author via Codex'),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inventory,freeze=None,seeds={},parameters=report['parameters'],environment=PV.environment(),outputs=PV.files_of(OUT),producer_report=report,note='Tracked wrapper does not discover ChatGPT outputs; explicit provenance sidecar.'))
print(json.dumps(dict(count=len(inventory),output=str(OUT)),ensure_ascii=False))
