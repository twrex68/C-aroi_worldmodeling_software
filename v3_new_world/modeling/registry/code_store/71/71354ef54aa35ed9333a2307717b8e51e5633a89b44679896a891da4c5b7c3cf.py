"""Preserve built-in imagegen outputs byte-for-byte, with truthful generation metadata."""
from pathlib import Path
import sys,json,shutil
from PIL import Image
PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(PROJECT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
base=PROJECT/'ChatGPT/map_style_synthesis_20260923'
generated=Path('C:/Users/Zakalwe/.codex/generated_images/01a0d095-fc69-7a61-a300-2e737d5be7f2')
items=[('atlas','colorado_living_atlas.png','exec-6506b59f-e71e-4819-ad66-f1d094a792eb.png'),('copper','colorado_sculpted_copper_teal.png','exec-9712d3e3-3f88-4331-8076-c33782ae9655.png'),('prismatic','colorado_prismatic_survey.png','exec-076d9337-7a32-49a7-b1f7-291dff7596f7.png')]
out=base/'colorado_examples_v1'
out.mkdir(exist_ok=False)
sources=[]
for style,name,filename in items:
    source=generated/filename
    target=out/name
    shutil.copy2(source,target)
    assert PV.sha256(source)==PV.sha256(target)
    with Image.open(target) as im:
        dims=im.size
    sources.append(dict(style=style,path=str(source),sha256=PV.sha256(source),output=name,dimensions=dims))
prompts=base/'COLORADO_PREVIEW_PROMPTS_v1.json'
shutil.copy2(prompts,out/prompts.name)
data=json.loads(prompts.read_text(encoding='utf-8'))
for item in data['styles']:
    (out/(item['id']+'_prompt.txt')).write_text(data['shared']+'\n\n'+item['detail']+'\n',encoding='utf-8')
readme='''# Colorado: three illustrative style examples

Generated 2026-09-23 with the built-in `image_gen` tool. The three images use the same official USGS Colorado relief image as geographic reference and the previously authored style comparison board as colour/graphic reference.

- `colorado_living_atlas.png`: sage/ochre atlas with soft balanced relief.
- `colorado_sculpted_copper_teal.png`: warm sculpted relief and muted teal inland water.
- `colorado_prismatic_survey.png`: green/amber/coral/violet relative-elevation illustration.

Source: [USGS EROS Colorado relief](https://eros.usgs.gov/media-gallery/usa-elevation/colorado), labelled National Elevation Dataset (2008). Original downloaded archive and JPG are retained in `../colorado_reference_v1/`; the smaller reference and metadata are in `../colorado_reference_v2/`.

These are AI-generated illustrative previews, with approximate geometry and illustrative contour texture. No numerical elevation arrays were recoloured or validated. Regional relative-elevation colours demonstrate each full style in Colorado; they are not the fixed global Cëaroi metre palette. Pale summits are an illustration treatment and are not an observed snow mask. No numeric legend or exact measurement is claimed.

Exact shared/variant prompts are preserved in `COLORADO_PREVIEW_PROMPTS_v1.json` and in each standalone prompt text. Built-in tool seeds/model internals were not exposed; regenerating the prompts is not promised to reproduce identical pixels. The preservation script copies the outputs without changing their pixels and verifies SHA-256 identity.

Visual review: all three show a north-up full-state view, central/western mountains, eastern plains, the southern central valley, distinct requested palette families and readable titles. No ocean was added. Fine-feature identity and contour values are not verified. The comparison is art direction, separate from the deterministic array-renderer recipe in `../STYLE_GUIDE.md`.

The first reference preparation hit Pillow's large-image guard after the download had succeeded. The original is retained; v2 uses JPEG draft decoding for a smaller reference without allocating the full 293.6-million-pixel image. No production terrain, model, canon, style selection or source reference was overwritten.
'''
(out/'README.md').write_text(readme,encoding='utf-8')
reference=base/'colorado_reference_v2/colorado_geography_reference.jpg'
board=base/'design_board_v2/STYLE_COMPARISON.png'
inputs=sources+[dict(path=PV.rel(p),sha256=PV.sha256(p)) for p in (prompts,reference,board)]
report=dict(producer=Path(__file__).name,image_producer='built-in image_gen tool',authority='User request: show a synthesized example of each for Colorado; R73-1',purpose='Illustrative style comparison',status='generated preview; not DEM-rendered or geographically validated',inputs=inputs,seeds='Not exposed by image_gen',parameters=dict(prompt_file=prompts.name,geographic_reference=PV.rel(reference),style_reference=PV.rel(board),palette_variant='Colorado relative-elevation illustration'),checks=dict(byte_exact_copies=True,image_count=3,visual_review='completed'),limitations=['No numeric DEM consumed','Pixel-identical regeneration not guaranteed','Contours illustrative'])
(out/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
PV.write_provenance(out,dict(why=dict(authority=report['authority'],reason=report['purpose']),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inputs,freeze=None,seeds={},parameters=report['parameters'],environment=PV.environment(),outputs=PV.files_of(out),producer_report=report,note='Tracked command preserves and documents external tool generation; it is not the image generator.'))
print(json.dumps(dict(output=str(out),checks=report['checks'])))
