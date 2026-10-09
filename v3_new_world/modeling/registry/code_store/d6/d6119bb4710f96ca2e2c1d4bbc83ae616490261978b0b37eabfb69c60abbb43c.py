"""Read-only reference review; immutable contact sheets with R73 provenance."""
from pathlib import Path
import sys, json, textwrap, argparse
from PIL import Image, ImageOps, ImageDraw, ImageFont

PROJECT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT / 'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

source = PROJECT / 'Review/3rd party Reference images'
parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, required=True, help='New absolute output directory; existing directories are refused')
out = parser.parse_args().out.resolve()
out.mkdir(parents=True, exist_ok=False)
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 17)
titlefont = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 25)
files = sorted(p for p in source.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.avif'))
inventory = []
for start in range(0, len(files), 9):
    page = Image.new('RGB', (1680, 1350), '#f2efe9')
    draw = ImageDraw.Draw(page)
    draw.text((18, 12), f'Reference review | {start+1}-{min(start+9,len(files))} of {len(files)}', fill='#24313a', font=titlefont)
    for slot, path in enumerate(files[start:start+9]):
        idx = start + slot + 1
        x, y = (slot % 3)*560, (slot // 3)*430+55
        with Image.open(chr(92)*2 + '?' + chr(92) + str(path)) as raw:
            im = ImageOps.exif_transpose(raw).convert('RGB')
            size = im.size
            im.thumbnail((540, 330), Image.Resampling.LANCZOS)
            page.paste(im, (x+10+(540-im.width)//2, y+(330-im.height)//2))
        label = f'{idx:02d} | {path.name}'
        for j, line in enumerate(textwrap.wrap(label, 58)):
            draw.text((x+12,y+338+j*20), line, font=font, fill='#24313a')
        inventory.append(dict(id=f'R{idx:02d}', path=PV.rel(path), width=size[0], height=size[1], sha256=PV.sha256(Path(chr(92)*2 + '?' + chr(92) + str(path)))))
    page.save(out / f'contact_{start//9+1:02d}.jpg', quality=94)
report = dict(producer=Path(__file__).name, authority='User request 2026-09-23; R73-1', purpose='Visual reference review only', inputs=inventory, parameters=dict(cell=[560,430], per_page=9), seeds='none; deterministic', count=len(files))
(out/'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
PV.write_provenance(out, dict(why=dict(authority=report['authority'], reason=report['purpose'], requested_by='author via Codex'), run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0), code=PV.code_record(Path(__file__)), inputs=inventory, freeze=None, seeds={}, parameters=report['parameters'], environment=PV.environment(), outputs=PV.files_of(out), producer_report=report, note='Tracked wrapper does not discover ChatGPT outputs; producer writes the same provenance schema here.'))
print(json.dumps(dict(output=str(out),count=len(files)), ensure_ascii=False))


