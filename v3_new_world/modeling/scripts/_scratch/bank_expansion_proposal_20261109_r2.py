"""LP-E024 bank-expansion proposal: acquisition footprints for author approval.
REUSE CHECK: the 5 Nov footprint-proposal pattern (source_variety_proposal
20261105: same grids, renderer, mask conventions and plate discipline) and
the approved masks as the preserved cyan layer. This round proposes
ACQUISITION extents beyond the data in hand, so each panel shows the real
acquired hillshade centered in the proposed box with the not-yet-acquired
ring drawn explicitly; nothing is fabricated for unacquired ground. Two
options go to the author: A widens the three US neighborhoods to +-28 km;
C widens them to +-25 km and adds two new dissected-till-plain candidates
(southern Iowa, north-central Missouri) subject to the standard discovery,
acquisition and qualification gates, with fallback to A if either fails.
One comparison layout; no acquisition, terrain, attempt or admission here.
r2: the r1 plate clipped the candidate description lines at the right edge
and would have overflowed the footer; r2 wraps those lines on a taller page.
r1 was never presented; both renders are counted conservatively as layouts.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,math
import numpy as np
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'bank_expansion_proposal_20261109_r2';work=ev/'_w_bep2_20261109';out.mkdir();work.mkdir()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,j):
 with (out/name).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist());f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 from PIL import Image,ImageDraw,ImageFont
 from scipy.ndimage import binary_erosion
 import cearoi_render_v2 as RD
 prop=read(ev/'source_variety_proposal_20261105/READBACK.json')
 masks=ev/'source_variety_proposal_20261105/proposed_masks.npz'
 assert sha(masks)==prop['masks_sha256']
 approved={r['id']:r for r in prop['references']}
 insp=read(ev/'source_eligibility_20261031/INSPECTION.json')
 centres={ref['spec']['id']:ref['geometry']['centre_latlon'] for ref in insp['references']}
 basin_km2=12438181*0.025*0.025
 bank_now=3061.0
 A_HALF=28.0;C_HALF=25.0
 candidates=[dict(id='iowa_till',centre_latlon=[41.0,-94.2],half_km=17.0,
   basis='southern Iowa dissected till plain; same rolling dendritic family; USGS 3DEP bare earth, NAVD88'),
  dict(id='missouri_till',centre_latlon=[39.9,-92.9],half_km=17.0,
   basis='north-central Missouri dissected till plain; same family; USGS 3DEP bare earth, NAVD88')]
 def wgs84_box(lat,lon,half):
  dlat=half/111.1;dlon=half/(111.32*math.cos(math.radians(lat)))
  return [lon-dlon,lat-dlat,lon+dlon,lat+dlat]
 trio=['nebraska_loess','kansas_west','georgia_plain']
 optionA=dict(name='A: widen the qualified trio to +-28 km',per_source_km2=4*A_HALF*A_HALF,
  gross_bank_km2=3*4*A_HALF*A_HALF+324.0,
  note='no new sources or qualification lineages; one acquisition campaign on proven endpoints; exclusion cuts (settlements, works) drawn at the post-acquisition mask round as on 5 Nov')
 optionC=dict(name='C: trio to +-25 km plus two new till-plain neighborhoods',
  per_source_km2=4*C_HALF*C_HALF,new_candidates=[c['id'] for c in candidates],
  gross_bank_km2=3*4*C_HALF*C_HALF+324.0+sum(4*c['half_km']**2 for c in candidates),
  note='stronger cross-region variety against the open sheet-scale repetition concern (TA-011); the two candidates pass the full discovery/acquisition/qualification gates first, with fallback to option A if either fails')
 # The plate: three panels of real acquired hillshade centered in the
 # proposed acquisition box; the unacquired ring is gray and labeled.
 page=Image.new('RGB',(1640,2900),'white');d=ImageDraw.Draw(page)
 font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
 d.text((20,10),'LP-E024 bank-expansion ACQUISITION proposal | unit-1 basin needs composed coverage',font=font,fill='black')
 d.text((20,46),'Question: approve option A (yellow +-28 km trio) or option C (orange +-25 km trio + two new till-plain neighborhoods)?',font=small,fill='black')
 d.text((20,72),'Cyan = approved 5 Nov masks (preserved). Hillshade = acquired data in hand (38 km). Gray ring = proposed acquisition, NOT yet acquired or shown.',font=small,fill='black')
 d.text((20,98),'Basin editable 7,774 km2; bank now 3,061 km2. Gross after A: 9,733 km2. Gross after C: 9,148 km2 (trio 7,500 + anchors 324 + candidates 1,156x2 if qualified).',font=small,fill='black')
 rows=[]
 with np.load(masks) as mk:
  for i,ident in enumerate(trio):
   ref=approved[ident];g=Path(ref['grid']);assert sha(g)==ref['grid_sha256']
   with np.load(g) as f:z=f['height_m']
   appr=mk[ident+'_proposed']
   shade=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.))
   edge=appr&~binary_erosion(appr,iterations=5)
   shade[edge]=[0,210,235]
   H=760
   panel=Image.new('RGB',(H,H),(225,225,225))
   dd=ImageDraw.Draw(panel)
   frameA=A_HALF;px_per_km=H/(2*frameA)
   data_half=z.shape[0]*0.025/2.0
   dp=int(round(2*data_half*px_per_km))
   off=(H-dp)//2
   panel.paste(Image.fromarray(shade).resize((dp,dp),Image.Resampling.LANCZOS),(off,off))
   dd.rectangle([2,2,H-3,H-3],outline=(255,190,0),width=5)
   cpx=int(round((frameA-C_HALF)*px_per_km))
   dd.rectangle([cpx,cpx,H-cpx,H-cpx],outline=(255,120,0),width=4)
   lat,lon=centres[ident]
   top=132+i*830
   d.text((20,top),f'{ident} | centre {lat:.2f} N {abs(lon):.2f} W | approved {ref["area_km2"]:.0f} km2 -> A {4*A_HALF*A_HALF:.0f} km2 (yellow) / C {4*C_HALF*C_HALF:.0f} km2 (orange)',font=small,fill='black')
   page.paste(panel,(430,top+30))
   bar=int(round(10*px_per_km))
   d.line((445,top+30+H-18,445+bar,top+30+H-18),fill='black',width=5);d.text((455+bar,top+30+H-32),'10 km',font=small,fill='black')
   rows.append(dict(id=ident,centre_latlon=[lat,lon],grid=str(g),grid_sha256=ref['grid_sha256'],
    approved_area_km2=ref['area_km2'],
    optionA=dict(half_km=A_HALF,box_km=[[-A_HALF,-A_HALF,A_HALF,A_HALF]],gross_km2=4*A_HALF*A_HALF,acquisition_bbox_wgs84=wgs84_box(lat,lon,A_HALF)),
    optionC=dict(half_km=C_HALF,box_km=[[-C_HALF,-C_HALF,C_HALF,C_HALF]],gross_km2=4*C_HALF*C_HALF,acquisition_bbox_wgs84=wgs84_box(lat,lon,C_HALF))))
 y=132+3*830
 d.text((20,y),'Option C additional candidates (no data acquired; discovery/qualification gates first; fallback to A):',font=small,fill='black')
 line=y+28
 for c in candidates:
  lat,lon=c['centre_latlon']
  d.text((40,line),f"{c['id']} | centre {lat:.2f} N {abs(lon):.2f} W | +-{c['half_km']:.0f} km ({4*c['half_km']**2:.0f} km2 gross)",font=small,fill='black');line+=26
  d.text((64,line),c['basis'],font=small,fill='black');line+=30
 d.text((20,line+8),'Unchanged anchors: uruguay_lomadas, campina_cordoba, campina_guadalete (324 km2).',font=small,fill='black')
 d.text((20,line+36),'All six existing references and approvals preserved. Exclusion cuts, imagery, datum, variety',font=small,fill='black')
 d.text((20,line+64),'and no-copy gates run per source after acquisition. This plate approves footprints only.',font=small,fill='black')
 plate=out/'proposal.png'
 page.save(plate)
 report=dict(status='BANK_EXPANSION_FOOTPRINT_PROPOSAL_NOT_ADOPTED',
  consumer='unit-1 (LP-E024) basin-wide composition; basin editable 7,774 km2 against the 3,061 km2 bank',
  options=dict(A=optionA,C=optionC),references=rows,candidates=candidates,
  unchanged=['uruguay_lomadas','campina_cordoba','campina_guadalete'],
  plate=str(plate),plate_sha256=sha(plate),layouts=1,terrain_attempts=0,physical_steps=0,
  limitations=['Footprint and acquisition-extent proposal only; no data acquired, no source admitted, no shaping.','The unacquired ring is schematic gray; its terrain is unknown until acquisition.','Candidate neighborhoods are named from the same subclass family and provider lineage; their qualification may fail, with fallback to option A.','Per-source exclusion cuts and all qualification, imagery, datum, variety and no-copy gates follow after acquisition.'])
 save('READBACK.json',report)
 print(json.dumps(dict(plate=str(plate),optionA_gross=optionA['gross_bank_km2'],optionC_gross=optionC['gross_bank_km2'])),flush=True)
