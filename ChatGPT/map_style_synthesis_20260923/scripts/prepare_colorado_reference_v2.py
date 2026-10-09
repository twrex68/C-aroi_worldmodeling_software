"""Low-memory JPEG draft of the already downloaded official USGS reference."""
from pathlib import Path
import sys,json
from PIL import Image
PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(PROJECT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
source=PROJECT/'ChatGPT/map_style_synthesis_20260923/colorado_reference_v1/colorado_ned_original.jpg'
out=PROJECT/'ChatGPT/map_style_synthesis_20260923/colorado_reference_v2'
Image.MAX_IMAGE_PIXELS=350_000_000
with Image.open(source) as im:
    original=im.size
    im.draft('RGB',(2400,2400))
    im.thumbnail((2400,2400),Image.Resampling.LANCZOS)
    display=im.convert('RGB')
out.mkdir(exist_ok=False)
display.save(out/'colorado_geography_reference.jpg',quality=96)
report=dict(producer=Path(__file__).name,authority='User request: Colorado examples; R73-1',purpose='Imagegen geographic reference only, not numeric DEM',source_page='https://eros.usgs.gov/media-gallery/usa-elevation/colorado',source_data_label='National Elevation Dataset (2008)',download_url='https://edcintl.cr.usgs.gov/downloads/sciweb1/shared/co/media_gallery/shaded_relief/colorado_ned_jpg.zip',inputs=[dict(path=PV.rel(source),sha256=PV.sha256(source))],original_dimensions=original,preview_dimensions=display.size,parameters=dict(jpeg_draft=True,max_preview_dimension=2400),seeds=None)
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
PV.write_provenance(out,dict(why=dict(authority=report['authority'],reason=report['purpose']),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=report['inputs'],freeze=None,seeds={},parameters=report['parameters'],environment=PV.environment(),outputs=PV.files_of(out),producer_report=report))
print(json.dumps(report))
