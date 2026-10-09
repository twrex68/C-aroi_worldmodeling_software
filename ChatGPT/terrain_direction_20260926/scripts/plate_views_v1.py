"""Split long existing review plates into readable viewing pages; sources unchanged."""
from pathlib import Path
import sys, json
from PIL import Image
ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'ChatGPT/terrain_direction_20260926/plate_views_v1'
OUT.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV
inputs=[]
for stem in ['ela_tarem_v4_review_sites','lp_v5_review_sites']:
    p=ROOT/'Review/overlays and ai output/S12_sheet_build_v3'/f'{stem}.png'
    with Image.open(p) as im:
        for k,y in enumerate(range(0,im.height,1950),1):
            im.crop((0,max(0,y-30),im.width,min(im.height,y+1950))).save(OUT/f'{stem}_{k:02}.png')
    inputs.append(dict(path=PV.rel(p),sha256=PV.sha256(p)))
report=dict(purpose='Read existing long plates at legible resolution; no terrain changes',inputs=inputs,parameters=dict(page_height=1950,overlap=30),seeds={})
(OUT/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
PV.write_provenance(OUT,dict(why=dict(authority='Author instruction-set request 2026-09-26; R73-1',reason=report['purpose']),run=dict(command=sys.argv,cwd=str(Path.cwd()),return_code=0),code=PV.code_record(Path(__file__)),inputs=inputs,freeze=None,seeds={},parameters=report['parameters'],environment=PV.environment(),outputs=PV.files_of(OUT)))
print(str(OUT))
