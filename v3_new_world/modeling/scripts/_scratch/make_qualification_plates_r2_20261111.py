"""Repair fine-imagery display and DEMNAS label; preserve and charge originals."""
from pathlib import Path
S=Path(__file__).resolve().parent;raw=(S/'qualification_evidence_plates_20261111.py').read_text()
raw=raw.replace('district_qualification_plates_20261111/out','district_qualification_plates_r2_20261111/out')
start=raw.index("r=rows[0];z,a=load(r);");end=raw.index("page=Image.new('RGB',(2140,2200)",start)
raw=raw[:start]+"r=rows[0];z,a=load(r);plates.append(read(b/'district_qualification_plates_20261111/out/PLATES.json')['plates'][0])\n"+raw[end:]
old=" panel(page,d,pictures(z[sl],a['valid'][sl],photo,a['prior_anchor'][sl],a['kept_candidate'][sl]),top,['Retained 25 m DTM; same 3 x 3 km','Aerial imagery; about 3 m image support'],span=3)"
new=""" fine=registered_image(folder,'raw_gis_assets.zip',ir,dt*Affine.scale(120/800),r['crs_wkt'],(800,800));terrain=pictures(z[sl],a['valid'][sl],photo,a['prior_anchor'][sl])[0];terrain=np.asarray(Image.fromarray(terrain).resize((800,800),Image.Resampling.LANCZOS)).copy();rgb=fine[:3].transpose(1,2,0).copy()
 selected=np.asarray(Image.fromarray(a['kept_candidate'][sl]).resize((800,800),Image.Resampling.NEAREST));edge=selected&~binary_erosion(selected,iterations=2,border_value=1)
 for pic in [terrain,rgb]:pic[edge]=[210,0,130]
 panel(page,d,[terrain,rgb],top,['Retained 25 m DTM; same 3 x 3 km','Aerial imagery retained at 3.75 m view spacing'],span=3)"""
assert raw.count(old)==1;raw=raw.replace(old,new).replace('Magenta marks the retained candidate.','Thin magenta = retained candidate edge; untinted context stays visible.').replace("['25 m source DTM: light 315/45, x2','Sentinel-2","['25 m source elevations: light 315/45, x2','Sentinel-2").replace('plates=plates,layouts=3,terrain_attempts=0','plates=plates,layouts=2,total_round_layouts=5,terrain_attempts=0')
with (S/'qualification_evidence_plates_20261111_r2.py').open('x',encoding='utf-8') as f:f.write(raw)
p=S/'verify_qualification_evidence_20261111.py';raw=p.read_text().replace('district_qualification_plates_20261111/out/PLATES.json','district_qualification_plates_r2_20261111/out/PLATES.json');p.write_text(raw,encoding='utf-8')
