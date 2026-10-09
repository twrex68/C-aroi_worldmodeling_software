"""Preserve an eight-image bathymetry review inventory and contact sheet.

Sources are untouched. Image pixels are visual evidence, not bathymetric data.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'Review/3rd party Reference images'
OUT=ROOT/'ChatGPT/physical_model/outputs/bathymetry_reference_review_20260920_01'
OUT.mkdir(exist_ok=False)
names=['Bathymetric 1.jpg','bathymetry 2.jpg','bathymetry 3.jpg',
       'bathymetry and topo global.jpg','carribean bathy and topo.jpg',
       'island topo and bathy.jpg','nathymetry global.jpg',
       'shore bathymetry with labels.jpg']
tiles=[]; records=[]
for i,name in enumerate(names,1):
    path=SOURCE/name
    blob=path.read_bytes()
    with Image.open(path) as im:
        im=ImageOps.exif_transpose(im).convert('RGB')
        width,height=im.size
        im.thumbnail((610,470))
        tile=Image.new('RGB',(640,520),'#f2efe9')
        tile.paste(im,((640-im.width)//2,(475-im.height)//2))
        draw=ImageDraw.Draw(tile)
        draw.text((12,483),f'BREF-{i:02d}: {name}',fill='black')
        draw.text((12,501),f'Original: {width} x {height} px',fill='black')
        tiles.append(tile)
    records.append(dict(id=f'BREF-{i:02d}',filename=name,width=width,height=height,
                        bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest()))
sheet=Image.new('RGB',(1280,2080),'#f2efe9')
for i,tile in enumerate(tiles): sheet.paste(tile,((i%2)*640,(i//2)*520))
sheet.save(OUT/'bathymetry_reference_contact_sheet_v1.jpg',quality=94)
sources=['AGENTS.md','prompts/CEAROI_MASTER_PROMPT_physical.md',
 'CEAROI_CURRENT_STATE_MANIFEST.md','CEAROI_PROJECT_AND_GOALS.md',
 'CEAROI_S6_PLAN_2026-09-19.md','AUTHOR_GAZETTEER_TABLES.md',
 'AUTHOR_RULINGS_2026-09-19_R14.md','AUTHOR_RULINGS_2026-09-19_R15.md',
 'AUTHOR_RULINGS_2026-09-19_R23.md','AUTHOR_RULINGS_2026-09-20_R28.md',
 'v3_new_world/CEAROI_V3_CONSTANTS.md','v3_new_world/CEAROI_V3_MAP_BUILD_INSTRUCTIONS.md',
 'v3_new_world/layers/CEAROI_L2_TECTONICS.md','v3_new_world/layers/CEAROI_L3_TOPOGRAPHY.md',
 'reference/CEAROI_WORLD_REFERENCE.md','CEAROI_TERRAIN_DETAIL_PROPOSAL_2026-09-20.md',
 'ChatGPT/CEAROI_TERRAIN_DETAIL_COMPARISON_2026-09-20.md']
hashes={}
for relative in sources:
    data=(ROOT/relative).read_bytes()
    hashes[relative]=hashlib.sha256(data).hexdigest()
    target=OUT/'source_snapshot'/relative
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(data)
record=dict(created_utc=datetime.now(timezone.utc).isoformat(),
            purpose='Visual bathymetry reference analysis; no DEM inversion or terrain generation',
            reference_images=records,project_source_sha256=hashes)
with (OUT/'bathymetry_reference_inventory_v1.json').open('x',encoding='utf-8') as f:
    json.dump(record,f,indent=2)
print(json.dumps(records,indent=2))
