"""Render the last two authorized layouts from the saved review masks.
REUSE: qualification_bank_20261111_r2.py pictures, maps, locator and fonts;
qualification_masks_20261110.py contextual confirmation convention. No new
terrain or masks are computed. Every text block is bounded before saving.
"""
import sys
import numpy as np
import rasterio
from PIL import Image,ImageDraw
from qualification_bank_20261111_r2 import root,b,read,sha,save,pictures,maps,locator,text,FONT,SMALL,TITLE
O=b/'district_priority_plates_20261111/out'
def block(d,x,y,s,width=34,bottom=780):
 end=text(d,(x,y),s,width=width);assert end<=bottom,(s,end,bottom);return end+18
def main():
 O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
 report=read(b/'district_priority_masks_20261111/out/READBACK.json');assert sha(root/report['mask_path'])==report['mask_sha256'];plates=[]
 with np.load(root/report['mask_path']) as masks:
  for idx,r in enumerate(report['references']):
   sid=r['id'];assert sha(root/r['grid'])==r['grid_sha256'] and sha(root/r['cache'])==r['cache_sha256']
   with rasterio.open(root/r['grid']) as ds:z=ds.read(1)
   with np.load(root/r['cache']) as f:photo=f['photo'];valid=f['valid'];old=f['prior_anchor']
   water=masks[sid+'_water'];candidate=masks[sid+'_candidate']
   if idx==0:
    page=Image.new('RGB',(2140,1240),'white');d=ImageDraw.Draw(page)
    text(d,(30,20),'2 / 3 | Uruguay: conservative A1 expansion proposal',TITLE,width=130)
    text(d,(30,67),'Keep this proposed footprint for final source qualification?',FONT,width=130)
    text(d,(30,110),'Magenta = proposed addition; cyan = accepted anchor; blue = mapped water; pale = withheld. North up.',width=150)
    maps(page,d,pictures(z,valid,photo,old,candidate,water),165)
    y=block(d,1700,180,f'Additional candidate: {r["candidate_km2"]:,.2f} km2. Same Uruguay IDE source; eight A1 examples remain.')
    y=block(d,1700,y,f'If qualified and confirmed: A1 {report["potential_total_km2"]:,.2f} km2; shortfall {report["potential_shortfall_km2"]:,.2f} km2; USGS {report["potential_USGS_share"]:.2%}.')
    y=block(d,1700,y,'Withhold missing-tile edges (1.5 km), prior anchor (75 m), water/wetlands (100 m), built cover (250 m), eastern image gaps and non-grass/crop cover.')
    y=block(d,1700,y,'25 m DTM unchanged. Native 2.5 m product, EGM2008 lineage. Seams, overview support and current small works remain qualification limits.')
    locator(d,1720,870,r['centre_latlon'])
    text(d,(30,1120),'Historical Landsat WELD image and ESA WorldCover 2021 v200 support screening, not current feature certification.',width=150)
    text(d,(30,1160),'Review only: no admission. Accepted 6,920.196875 km2 and all eight source masks remain unchanged.',width=150)
    p=O/'uruguay_proposal_2.png';question='Keep this proposed footprint for final source qualification?'
   else:
    if idx==1:
     page=Image.new('RGB',(2140,2250),'white');d=ImageDraw.Draw(page)
     text(d,(30,20),'3 / 3 | Priority tropical sources: Papua and Haiti',TITLE,width=130)
     text(d,(30,65),'Keep these approved windows as priorities for recovery and qualification?',FONT,width=140)
     text(d,(30,107),'Gray terrain = missing; blue = mapped water; orange = zero height outside mapped water. North up.',width=150)
    top=165+(idx-1)*980;title='Papua, Mamberamo | huge-T' if idx==1 else 'Haiti, Massif de la Selle | large-T'
    text(d,(30,top),title+f' | {r["raw_numeric_km2"]:,.2f} km2 numeric, not admitted',FONT,width=130)
    pics=pictures(z,valid,photo,old,water=water)
    if idx==2:
     for pic in pics:pic[valid&(z==0)&~water]=[235,135,35]
    maps(page,d,pics,top+40,size=800);y=top+60
    paragraphs=(["DEMNAS: mixed radar/stereo surface, not proven bare earth. Only 67.04% of this 65 km frame has numeric coverage.","Four northern tile footprints are empty. Author reports no errors. Of the missing cells, 98.54% are mapped forest in WorldCover 2021.","Missing-data cause unresolved. Tropical canopy calibration, imagery gaps and product-use qualification remain open. One raw example, not a qualified huge-T bank."] if idx==1 else ["Published 1.5 m DTM, retained at 25 m. Full numeric coverage includes sea and unresolved zero-height areas.",f'{r["zero_height_outside_water_km2"]:,.2f} km2 has zero height outside mapped water (orange). Zero is also the mosaic NoData convention.',"Vertical datum was assumed EGM96, not established by survey metadata. Dataset licence and survey lineage remain unresolved. One raw example, not a qualified large-T bank."])
    for s in paragraphs:y=block(d,1700,y,s,bottom=top+650)
    locator(d,1720,top+710,r['centre_latlon'])
    if idx==1:continue
    text(d,(30,2160),'Both pairs use the same 65 x 65 km context. Dated cover is an imperfect screening aid; no DSM weights applied.',width=150)
    text(d,(30,2200),'Priority review only. No new bank admission, terrain composition, fitting or stereo production.',width=150)
    p=O/'priority_checks_3.png';question='Keep these approved windows as priorities for recovery and qualification?'
   page.save(p);plates.append(dict(path=str(p.relative_to(root)),sha256=sha(p),dimensions=list(page.size),question=question))
 save(O/'PLATES.json',dict(plates=plates,layouts=2,prior_charged_layout=1,mask_sha256=report['mask_sha256'],newly_admitted_area_km2=0))
if __name__=='__main__':main()
