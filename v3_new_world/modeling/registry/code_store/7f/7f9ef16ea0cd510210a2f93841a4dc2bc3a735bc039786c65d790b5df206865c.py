"""Retrieve an official USGS geographic reference for illustrative style previews."""
from pathlib import Path
import sys, json, urllib.request, zipfile, io
from PIL import Image, ImageOps
PROJECT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(PROJECT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
out=PROJECT/'ChatGPT/map_style_synthesis_20260923/colorado_reference_v1'
url='https://edcintl.cr.usgs.gov/downloads/sciweb1/shared/co/media_gallery/shaded_relief/colorado_ned_jpg.zip'
with urllib.request.urlopen(url,timeout=90) as response:
    data=response.read()
out.mkdir(exist_ok=False)
(out/'colorado_ned_jpg.zip').write_bytes(data)
with zipfile.ZipFile(io.BytesIO(data)) as z:
    names=[n for n in z.namelist() if n.lower().endswith(('.jpg','.jpeg'))]
    name=max(names,key=lambda n:z.getinfo(n).file_size)
    raw=z.read(name)
    (out/'colorado_ned_original.jpg').write_bytes(raw)
with Image.open(io.BytesIO(raw)) as im:
    original=im.size
    display=ImageOps.exif_transpose(im).convert('RGB')
    display.thumbnail((2400,2400),Image.Resampling.LANCZOS)
    display.save(out/'colorado_geography_reference.jpg',quality=96)
report=dict(producer=Path(__file__).name,authority='User request: show each style for Colorado; R73-1',purpose='Geographic reference for generated illustrations, not DEM input',source_page='https://eros.usgs.gov/media-gallery/usa-elevation/colorado',source_data_label='National Elevation Dataset (2008)',download_url=url,archive_member=name,original_dimensions=original,preview_dimensions=display.size,seed=None)
(out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
PV.write_provenance(out,dict(why=dict(authority=report['authority'],reason=report['purpose']),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=[dict(url=url)],freeze=None,seeds={},parameters={},environment=PV.environment(),outputs=PV.files_of(out),producer_report=report))
print(json.dumps(report))
