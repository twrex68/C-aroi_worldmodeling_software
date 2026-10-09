"""Inventory third-party geography images and make bounded review contact sheets."""
import hashlib
import json
import math
import textwrap
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / 'Review/3rd party Reference images'
OUT = ROOT / 'ChatGPT/physical_model/outputs/reference_classification_20260920_01'
OUT.mkdir(exist_ok=False)
extensions = {'.jpg', '.jpeg', '.png', '.avif', '.webp', '.tif', '.tiff', '.bmp'}
files = sorted((p for p in SOURCE.rglob('*') if p.is_file() and p.suffix.lower() in extensions), key=lambda p: p.relative_to(SOURCE).as_posix().casefold())
prior = json.loads((ROOT / 'ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01/bathymetry_reference_inventory_v2.json').read_text(encoding='utf-8'))
bref = {item['filename']: item['id'] for item in prior['reference_images']}
records = []
tiles = []
for index, path in enumerate(files, 1):
    relative = path.relative_to(SOURCE).as_posix()
    rid = f'REF-{index:03d}'
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
        dimensions = list(im.size)
        im.thumbnail((610, 450))
        tile = Image.new('RGB', (640, 550), '#f1eee7')
        tile.paste(im, ((640-im.width)//2, (460-im.height)//2))
        draw = ImageDraw.Draw(tile)
        draw.text((10, 465), rid + '  ' + bref.get(path.name, ''), fill='black')
        for row, line in enumerate(textwrap.wrap(relative, width=91)):
            draw.text((10, 481 + row*14), line, fill='black')
        draw.text((10, 532), f'{dimensions[0]} x {dimensions[1]} px', fill='black')
        tiles.append(tile)
    records.append({'id': rid, 'relative_path': relative, 'absolute_path': path.as_posix(),
        'width': dimensions[0], 'height': dimensions[1], 'bytes': path.stat().st_size,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'prior_bathymetry_id': bref.get(path.name),
        'contact_sheet': f'contact_{(index-1)//6+1:02d}.jpg'})
for start in range(0, len(tiles), 6):
    group = tiles[start:start+6]
    sheet = Image.new('RGB', (1280, math.ceil(len(group)/2)*550), '#f1eee7')
    for j, tile in enumerate(group):
        sheet.paste(tile, ((j%2)*640, (j//2)*550))
    sheet.save(OUT / f'contact_{start//6+1:02d}.jpg', quality=94)
source_hashes = {}
for relative in ['AGENTS.md', 'prompts/CEAROI_MASTER_PROMPT_physical.md',
    'CEAROI_CURRENT_STATE_MANIFEST.md', 'CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md',
    'AUTHOR_RULINGS_2026-09-20_R29.md', 'AUTHOR_RULINGS_2026-09-20_R30.md',
    'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md']:
    data = (ROOT/relative).read_bytes()
    target = OUT/'source_snapshot'/relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    source_hashes[relative] = hashlib.sha256(data).hexdigest()
inventory = {'_meta': {'producer': Path(__file__).name, 'created_utc': datetime.now(timezone.utc).isoformat(),
    'purpose': 'Visual reference classification, not DEM extraction or terrain generation',
    'thumbnail_tile_px': [640,550], 'images_per_contact_sheet': 6,
    'id_policy': 'IDs fixed by this inventory; append future references without renumbering existing IDs'},
    'references': records, 'project_source_sha256': source_hashes}
with (OUT/'reference_inventory_v1.json').open('x', encoding='utf-8') as stream:
    json.dump(inventory, stream, indent=2, ensure_ascii=False)
print(json.dumps({'reference_count': len(records), 'contact_sheets': math.ceil(len(records)/6),
    'references': [{key: row[key] for key in ['id','relative_path','width','height','prior_bathymetry_id']} for row in records]}, indent=2, ensure_ascii=False))
