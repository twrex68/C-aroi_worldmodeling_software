"""Read reference art, preserve sources, write review proxies and a hashed inventory.

No height data are inferred from RGB. Proxies are for visual inspection only.
"""
import hashlib
import json
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'Review' / '3rd party Reference images'
OUT = ROOT / 'ChatGPT' / 'physical_model' / 'outputs' / 'reference_detail_review_20260920_01'
OUT.mkdir(parents=True, exist_ok=True)
records = []
tiles = []
for index, path in enumerate(sorted(SOURCE.iterdir(), key=lambda p: p.name.lower()), 1):
    extended = '\\\\?\\' + str(path)
    with open(extended, 'rb') as source:
        blob = source.read()
    with Image.open(extended) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
        size = im.size
        im.thumbnail((1800, 1800))
        proxy = OUT / f'reference_{index:02d}.jpg'
        if proxy.exists():
            raise FileExistsError(proxy)
        im.save(proxy, quality=92)
        small = im.copy()
        small.thumbnail((430, 290))
        tile = Image.new('RGB', (450, 340), '#eeeeee')
        tile.paste(small, ((450-small.width)//2, 5))
        ImageDraw.Draw(tile).text((10, 301), f'{index:02d}: {path.name[:50]}', fill='black')
        tiles.append(tile)
    records.append(dict(id=index, filename=path.name, width=size[0], height=size[1],
                        bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest(), proxy=proxy.name))
with (OUT / 'reference_inventory_v1.json').open('x', encoding='utf-8') as target:
    json.dump({'purpose': 'Visual references; not measured elevation or depth data', 'images': records}, target, indent=2)
sheet = Image.new('RGB', (450*3, 340*((len(tiles)+2)//3)), 'white')
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i%3)*450, (i//3)*340))
sheet.save(OUT / 'reference_contact_sheet_v1.jpg', quality=90)
print(json.dumps(records, indent=2))
