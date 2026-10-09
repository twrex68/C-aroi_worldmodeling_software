"""Read-only source inventory and viewing sheets for the 2026-09-26 proposal."""
from pathlib import Path
import hashlib, json, sys, textwrap
from PIL import Image, ImageOps, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'ChatGPT/terrain_direction_20260926/reference_review_v1'
OUT.mkdir(parents=True, exist_ok=False)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 19)
bold = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 28)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
inventory = []
for prefix, folder in [('T', 'topography and bathymetry'), ('H', 'Hydrology')]:
    source = ROOT / 'Review/3rd party Reference images' / folder
    paths = sorted([p for p in source.rglob('*') if p.is_file()], key=lambda p: str(p.relative_to(source)).lower())
    files = [p for p in paths if p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.avif', '.webp', '.tif', '.tiff', '.bmp')]
    for start in range(0, len(files), 4):
        sheet = Image.new('RGB', (1600, 1360), '#f2efe9')
        draw = ImageDraw.Draw(sheet)
        draw.text((20, 12), f'{folder} | {start+1}-{min(start+4,len(files))} of {len(files)}', font=bold, fill='#24313a')
        for slot, path in enumerate(files[start:start+4]):
            ref = f'{prefix}{start+slot+1:02}'
            x, y = (slot % 2)*800, (slot // 2)*645 + 60
            with Image.open(path) as raw:
                im = ImageOps.exif_transpose(raw).convert('RGB')
                size = im.size
                im.thumbnail((780, 530), Image.Resampling.LANCZOS)
                sheet.paste(im, (x+10+(780-im.width)//2, y+(530-im.height)//2))
            for j, line in enumerate(textwrap.wrap(f'{ref} | {path.name}', 68)):
                draw.text((x+12, y+535+j*23), line, font=font, fill='#24313a')
            inventory.append(dict(id=ref, path=path.relative_to(ROOT).as_posix(), width=size[0], height=size[1], sha256=digest(path), contact=f'{prefix}_{start//4+1:02}.jpg'))
        sheet.save(OUT/f'{prefix}_{start//4+1:02}.jpg', quality=95)
report = dict(producer=Path(__file__).name, purpose='Source-image visual review only; no model generation or source image edits', count=len(inventory), inputs=inventory, parameters=dict(per_page=4, sheet_size=[1600,1360]), seeds={})
(OUT/'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
sys.path.insert(0, str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
PV.write_provenance(OUT, dict(why=dict(authority='Author instruction-set request 2026-09-26; R73-1', reason=report['purpose'], requested_by='author via Codex'), run=dict(command=sys.argv, cwd=str(Path.cwd()), return_code=0), code=PV.code_record(Path(__file__)), inputs=inventory, freeze=None, seeds={}, parameters=report['parameters'], environment=PV.environment(), outputs=PV.files_of(OUT), producer_report=report, note='Viewing artifacts only. Explicit sidecar because tracked runner does not discover ChatGPT outputs.'))
print(json.dumps(dict(count=len(inventory), output=str(OUT)), ensure_ascii=False))
