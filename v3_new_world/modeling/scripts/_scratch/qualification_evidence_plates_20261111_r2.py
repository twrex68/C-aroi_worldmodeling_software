"""R117 evidence plates from saved, registered sources; no terrain edits.
REUSE: qualification_bank_20261111_r2 rendering, locator and text flow.
Keep source/imagery frames aligned and distinguish diagnosis from admission.
"""
import sys
import numpy as np
import rasterio
from rasterio.transform import Affine
from scipy.ndimage import binary_erosion
from PIL import Image,ImageDraw
from qualification_bank_20261111_r2 import text,locator,pictures,TITLE,FONT,SMALL
from qualification_bank_20261110 import root,b,read,sha,save,registered_image
O=b/'district_qualification_plates_r2_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
report=read(b/'district_qualification_capacity_r2_20261111/out/REPORT.json');rows=report['references'];plates=[]
folder=b/'district_qualification_context_r4_20261111/out';im=read(folder/'manifest.json')
def load(r):
 assert sha(root/r['grid'])==r['grid_sha256'] and sha(root/r['cache'])==r['cache_sha256']
 with rasterio.open(root/r['grid']) as ds:z=ds.read(1)
 with np.load(root/r['cache']) as f:data={k:f[k] for k in f.files}
 return z,data
def panel(page,d,pics,top,labels,span=65,size=800):
 for x,pic,lab in zip((30,860),pics,labels):
  text(d,(x,top),lab,width=65);page.paste(Image.fromarray(pic).resize((size,size),Image.Resampling.LANCZOS),(x,top+37));d.rectangle((x,top+37,x+size,top+37+size),outline='black')
  km=10 if span==65 else .5;length=round(size*km/span);sy=top+size+55;d.line((x,sy,x+length,sy),fill='black',width=5);text(d,(x+length+10,sy-13),f'{km:g} km',width=12)
def finish(page,name,question):
 p=O/name;page.save(p);plates.append(dict(path=str(p.relative_to(root)),sha256=sha(p),dimensions=list(page.size),question=question))
r=rows[0];z,a=load(r);plates.append(read(b/'district_qualification_plates_20261111/out/PLATES.json')['plates'][0])
page=Image.new('RGB',(2140,2200),'white');d=ImageDraw.Draw(page);q='Which small works and vegetation remain visible within the retained source?'
text(d,(30,20),'2 / 3 | Uruguay A1: paired 3 km detail checks',TITLE,width=130);text(d,(30,65),q,FONT,width=135)
for i,name in enumerate(['north','south']):
 ir=next(x for x in im['assets'] if x['id']=='uruguay_detail_'+name+'_imagery');t=Affine(*r['transform'][:6]);x,y=ir['centre_utm'];c,f=(~t)*(x,y);c0=int(round(c-60));r0=int(round(f-60));sl=np.s_[r0:r0+120,c0:c0+120];dt=t*Affine.translation(c0,r0);photo=registered_image(folder,'raw_gis_assets.zip',ir,dt,r['crs_wkt'],(120,120));top=130+i*990
 fine=registered_image(folder,'raw_gis_assets.zip',ir,dt*Affine.scale(120/800),r['crs_wkt'],(800,800));terrain=pictures(z[sl],a['valid'][sl],photo,a['prior_anchor'][sl])[0];terrain=np.asarray(Image.fromarray(terrain).resize((800,800),Image.Resampling.LANCZOS)).copy();rgb=fine[:3].transpose(1,2,0).copy()
 selected=np.asarray(Image.fromarray(a['kept_candidate'][sl]).resize((800,800),Image.Resampling.NEAREST));edge=selected&~binary_erosion(selected,iterations=2,border_value=1)
 for pic in [terrain,rgb]:pic[edge]=[210,0,130]
 panel(page,d,[terrain,rgb],top,['Retained 25 m DTM; same 3 x 3 km','Aerial imagery retained at 3.75 m view spacing'],span=3)
 y=text(d,(1700,top+10),f'{name.title()} inset. North up. UTM zone 21S centre {x:,.1f} E, {y:,.1f} N. Thin magenta = retained candidate edge; untinted context stays visible.',width=33)
 y=text(d,(1700,y+24),'Grass/crop land contains natural drainage and visible human works. Roads, ponds and planted tree blocks are screening evidence, not proof of a clean bare-earth surface.',width=33)
 text(d,(1700,y+24),'The dated mosaic and two local checks cannot certify every candidate cell. No cutting, filtering or synthetic replacement heights were applied.',width=33)
text(d,(30,2130),'Uruguay IDE national orthophotos 2017-2018 and national MDT. Fine imagery is evidence, not a terrain seed.',width=150)
finish(page,'uruguay_details.png',q)
page=Image.new('RGB',(2140,2300),'white');d=ImageDraw.Draw(page);q='Which apparent gaps are source coverage, and which remain unresolved?'
text(d,(30,20),'3 / 3 | Papua and Haiti: coverage diagnosis with 2021 imagery',TITLE,width=130);text(d,(30,65),q,FONT,width=135)
for i,r in enumerate(rows[1:]):
 z,a=load(r);pics=list(pictures(z,a['valid'],a['photo'],a['prior_anchor']));top=135+i*1060
 if i==0:
  for p in pics:p[~a['valid']]=((p[~a['valid']].astype(float)*.35)+np.array([220,145,30])*.65).astype('uint8')
  title='Papua Mamberamo: 67.04% numeric';notes=['Orange = missing elevations, including four northern tile footprints. It does not mark sea.',f"{r['missing_forest_cells']/r['missing_cells']:.2%} of missing cells are mapped forest. Current catalogue and identify requests timed out; the cause is unresolved.",'DEMNAS is a mixed radar/stereo product. Independent vegetation calibration is still required. No confidence weights applied.']
 else:
  for p in pics:
   p[a['zero_outside']]=[225,145,30];p[a['zero_inside']]=[200,0,120];edge=a['survey_footprint']&~binary_erosion(a['survey_footprint'],iterations=6);p[edge]=[0,190,190]
  title='Haiti Massif de la Selle: survey boundary';notes=[f"Zero heights outside mapped water: {r['zero_nonwater_km2']:.3f} km2. Of these, {r['zero_nonwater_outside_survey_km2']:.3f} km2 lies outside the catalogue footprint (orange); {r['zero_nonwater_inside_survey_km2']:.3f} km2 lies inside (magenta).",'Cyan = published survey footprint, not an exact shoreline. Interior zeros still require diagnosis.','Use licence remains unprovided. Actual vertical datum remains unknown; catalogue EGM96 is assumed. No source admitted.']
 text(d,(30,top-28),title,FONT,width=130);panel(page,d,pics,top+15,['25 m source elevations: light 315/45, x2','Sentinel-2 annual composite 2021; ~65 m view'])
 y=top+20
 for s in notes:y=text(d,(1700,y),s,width=33)+22
 locator(d,1720,top+680,r['centre_latlon'])
text(d,(30,2250),'WorldCover/Copernicus 2021: CC BY 4.0. Keep ATTRIBUTION.md with all plates. Diagnostic evidence, not acceptance.',width=155)
finish(page,'priority_coverage.png',q)
save(O/'PLATES.json',dict(plates=plates,layouts=2,total_round_layouts=5,terrain_attempts=0,newly_admitted_area_km2=0,source_report_sha256=sha(b/'district_qualification_capacity_r2_20261111/out/REPORT.json')))
