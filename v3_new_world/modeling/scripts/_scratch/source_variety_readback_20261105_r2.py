"""Read wider saved GIS through the existing native sampler and source renderer.
REUSE CHECK: source_extent_proposal_20261101_r2 registered-image/readback line;
c1_dem_anchors_v8 native mosaics and cearoi_render_v2 fixed scientific lighting.
This is a discovery inspection, not a source-eligibility or terrain producer.
All terrain subclasses still require 6-12 varied qualified GIS examples before
and after shaping, connected organization, and no exact-copy/repetition proof.
"""
from pathlib import Path
import os,json,hashlib,contextlib,sys,traceback,zipfile,io,time
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
from rasterio.transform import Affine,from_bounds
from rasterio.warp import reproject,Resampling
import c1_dem_anchors_v8 as A
import cearoi_render_v2 as RD
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'source_variety_readback_20261105_r2';work=ev/'_w_svb_20261105_r2';out.mkdir();work.mkdir()
os.environ['NUMBA_CACHE_DIR']=str(work/'n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
 with Path(p).open('x',encoding='utf-8') as f:json.dump(j,f,indent=2);f.flush();os.fsync(f.fileno())
def fail(k,v,t):
 with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
acq=ev/'source_variety_acquisition_20261105_r3'
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 start=time.monotonic();report=read(acq/'READBACK.json');assert sha(acq/'SOURCES.json')==report['source_manifest_sha256']
 sources=read(acq/'SOURCES.json')['sources'];old=read(ev/'source_extent_proposal_20261101_r2/READBACK.json')
 sources.sort(key=lambda r:next(i for i,x in enumerate(old['references']) if x['id']==r['id']))
 imdir=Path(report['imagery_directory']);im=read(imdir/'manifest.json');assert sha(imdir/'manifest.json')==report['imagery_manifest_sha256'];assert sha(imdir/'raw_gis_assets.zip')==im['archive_sha256']
 ins=read(ev/'source_eligibility_20261031/INSPECTION.json');rows=[];plates=[];cache={}
 font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
 for i,row in enumerate(sources):
  ident=row['id'];ref=row['original_reference'];size=row['view_km'];n=int(round(size/.025));print('reading',ident,flush=True)
  if row.get('cached_context_reused'):
   p=ev/'source_extent_proposal_20261101_r2/source_context.npz';assert sha(p)==old['payload_sha256']
   with np.load(p) as f:z=f[ident+'_height_m'].astype('float64')
   geo=ref['geometry']
   spec=next(x['spec'] for x in ins['references'] if x['spec']['id']==ident);ip=Path(spec['imagery']);ir=next(x for x in read(ip/'manifest.json')['assets'] if x['id']==spec['imagery_id']);archive=ip/spec['imagery_archive']
  else:
   z,geo=A.source_grid(row['source'],size,.025,cache);ir=next(x for x in im['assets'] if x['reference_id']==ident);archive=imdir/'raw_gis_assets.zip'
  assert z.shape==(n,n) and np.isfinite(z).all()
  with zipfile.ZipFile(archive) as bundle:raw=bundle.read(ir['member'])
  assert hashlib.sha256(raw).hexdigest()==ir['sha256']
  with Image.open(io.BytesIO(raw)) as p:rgba=np.asarray(p.convert('RGBA'))
  assert rgba.shape[0]>=1024 and rgba.shape[1]>=1024
  t=Affine(*geo['target_transform'][:6]);photo=np.zeros((4,n,n),np.uint8)
  for b in range(4):reproject(rgba[:,:,b],photo[b],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
  assert np.all(photo[3]==255),'Incomplete registered image context'
  yy,xx=np.indices(z.shape);east=(t.c+(xx+.5)*t.a)/1000;north=(t.f+(yy+.5)*t.e)/1000
  def mask(box):
   x0,y0,x1,y1=box;return (east>=x0)&(east<x1)&(north>=y0)&(north<y1)
  original=mask(ref['accepted_box_km']);approved=mask(ref['proposed_box_km'])
  # Comparing like physical sample centres detects shifted resampling grids;
  # wider extents must not silently change the existing source identity.
  delta=None
  with np.load(ev/'source_extent_proposal_20261101_r2/source_context.npz') as prior:
   oldz=prior[ident+'_height_m'];margin=(n-oldz.shape[0])//2
   overlap=z[margin:margin+oldz.shape[0],margin:margin+oldz.shape[1]]
   delta=dict(max_m=float(np.max(np.abs(overlap-oldz))),rms_m=float(np.sqrt(np.mean((overlap-oldz)**2))))
  p=out/(ident+'.npz')
  with p.open('xb') as f:np.savez_compressed(f,height_m=z.astype('float32'),previous_approved=approved,original_core=original);f.flush();os.fsync(f.fileno())
  with np.load(p) as f:assert np.array_equal(f['height_m'],z.astype('float32')) and np.array_equal(f['previous_approved'],approved)
  terrain=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy()
  for arr in (terrain,rgb):
   arr[approved&~binary_erosion(approved,iterations=4)]=[0,210,235]
   arr[original&~binary_erosion(original,iterations=4)]=[240,0,160]
  if i%3==0:
   page=Image.new('RGB',(1640,2580),'white');draw=ImageDraw.Draw(page)
   draw.text((20,12),'Wider native GIS discovery | source suitability still under review | NOT Cëaroi terrain',font=font,fill='black')
   draw.text((20,49),'Cyan = approved footprint; magenta = original core. Outside cyan is discovery only, not eligible.',font=small,fill='black')
   draw.text((20,78),'Terrain retained at 25 m; fixed light 315/45, vertical x2, shade [0,1]. Imagery is dated land-cover context.',font=small,fill='black')
  top=120+(i%3)*810;lat,lon=geo['centre_latlon']
  draw.text((20,top),f'{ident} | {lat:.4f}, {lon:.4f} | {size:g} x {size:g} km | north up',font=font,fill='black')
  for x,arr in ((20,terrain),(840,rgb)):page.paste(Image.fromarray(arr).resize((760,760),Image.Resampling.LANCZOS),(x,top+35))
  bar=int(760*5/size);draw.line((35,top+775,35+bar,top+775),fill='black',width=5);draw.text((45+bar,top+760),'5 km',font=small,fill='black')
  record=dict(id=ident,source=row['source'],geometry=geo,imagery=ir,existing_approved_box_km=ref['proposed_box_km'],existing_core_box_km=ref['accepted_box_km'],saved_grid=str(p),saved_grid_sha256=sha(p),old_context_difference=delta,new_eligible_area_km2=0,status='DISCOVERY_NOT_ADOPTED',limitations=ref.get('limitations',[]))
  rows.append(record);save(out/(ident+'_READBACK.json'),record);print(ident,'readback saved',delta,time.monotonic()-start,flush=True)
  if i%3==2:
   p=out/f'discovery_{i//3+1}.png';page.save(p);plates.append(dict(path=str(p),sha256=sha(p)))
 save(out/'READBACK.json',dict(status='WIDER_DISCOVERY_READBACK_COMPLETE_NOT_ELIGIBILITY',references=rows,plates=plates,sampler_sha256=sha(A.__file__),renderer_sha256=sha(RD.__file__),terrain_attempts=0,physical_steps=0,new_footprints_adopted=False,layouts=len(plates),limitations=['Native accuracy and vertical datum accuracy are not inferred from sample spacing.','Registered imagery is historical; present land cover is not certified.','Spanish outer/inner overlap consistency remains a separate qualification.','No new donor eligibility until morphology/land-cover screening and author review.','No-copy adaptation is still required even with broader coverage.']))
 print('readback complete',time.monotonic()-start,flush=True)

