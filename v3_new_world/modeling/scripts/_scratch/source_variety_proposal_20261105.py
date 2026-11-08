"""Exact wider-US footprint proposal using the saved discovery and existing renderer.
REUSE CHECK: source_extent_proposal_r2 masks/registered imagery and anchors8
readback, reused without native resampling. No shaping or source admission.
"""
from pathlib import Path
import os,json,hashlib,contextlib,zipfile,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
from rasterio.transform import Affine,from_bounds
from rasterio.warp import reproject,Resampling
import cearoi_render_v2 as RD
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'source_variety_proposal_20261105';work=ev/'_w_svp_20261105';out.mkdir();work.mkdir()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
boxes={'nebraska_loess':[[-17,-17,17,10]],'kansas_west':[[-17,-4,17,17],[0,-17,17,-4]],'georgia_plain':[[-17,-17,9,17]]}
reasons={'nebraska_loess':'Add connected rolling terrain; omit northern settlement/pond context.','kansas_west':'Add branching terrain north/east; omit broad southwest valley-floor context.','georgia_plain':'Add connected dissected terrain; omit eastern settlement context.'}
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 r=read(ev/'source_variety_readback_20261105_r2/READBACK.json');rows=[];arrays={}
 page=Image.new('RGB',(1640,2580),'white');d=ImageDraw.Draw(page);font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',19)
 d.text((20,12),'Proposed wider US source footprints | all six original references preserved | NOT target terrain',font=font,fill='black')
 d.text((20,49),'Yellow = proposed addition; cyan = already approved. Outside both is excluded from this proposal.',font=small,fill='black')
 d.text((20,78),'38 km context, 25 m retained grids; fixed light 315/45, x2. Image dates/accuracy limits remain in readback.',font=small,fill='black')
 for i,ref in enumerate(r['references'][:3]):
  ident=ref['id'];p=Path(ref['saved_grid']);assert sha(p)==ref['saved_grid_sha256']
  with np.load(p) as f:z=f['height_m'];old=f['previous_approved']
  geo=ref['geometry'];t=Affine(*geo['target_transform'][:6]);yy,xx=np.indices(z.shape);east=(t.c+(xx+.5)*t.a)/1000;north=(t.f+(yy+.5)*t.e)/1000;proposed=np.zeros(z.shape,bool)
  for x0,y0,x1,y1 in boxes[ident]:proposed|=(east>=x0)&(east<x1)&(north>=y0)&(north<y1)
  assert np.all(proposed[old]);arrays[ident+'_proposed']=proposed
  ir=ref['imagery'];archive=ev/'source_variety_acquisition_20261105_r3/imagery/raw_gis_assets.zip'
  with zipfile.ZipFile(archive) as b:raw=b.read(ir['member'])
  assert hashlib.sha256(raw).hexdigest()==ir['sha256']
  with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
  photo=np.zeros((4,*z.shape),np.uint8)
  for b in range(4):reproject(rgba[:,:,b],photo[b],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
  assert (photo[3][proposed]==255).all();terrain=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy()
  for a in (terrain,rgb):
   a[~proposed]=(a[~proposed]*.3+255*.7).astype('uint8');a[proposed&~binary_erosion(proposed,iterations=5)]=[255,190,0];a[old&~binary_erosion(old,iterations=5)]=[0,210,235]
  top=120+i*810;d.text((20,top),f'{ident} | {proposed.sum()*.025**2:.0f} km² proposed | '+reasons[ident],font=small,fill='black')
  for x,a in ((20,terrain),(840,rgb)):page.paste(Image.fromarray(a).resize((760,760),Image.Resampling.LANCZOS),(x,top+35))
  d.line((35,top+775,135,top+775),fill='black',width=5);d.text((145,top+760),'5 km',font=small,fill='black')
  rows.append(dict(id=ident,grid=str(p),grid_sha256=sha(p),boxes_km=boxes[ident],area_km2=float(proposed.sum()*.025**2),added_area_km2=float((proposed&~old).sum()*.025**2),reason=reasons[ident],approved_footprint_preserved=True))
 p=out/'proposed_masks.npz'
 with p.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
 with np.load(p) as f:
  for k,v in arrays.items():assert np.array_equal(f[k],v)
 plate=out/'proposal.png';page.save(plate)
 result=dict(status='FOOTPRINT_PROPOSAL_NOT_ADOPTED',references=rows,plate=str(plate),plate_sha256=sha(plate),masks_sha256=sha(p),layouts=1,terrain_attempts=0,physical_steps=0,unchanged=['uruguay_lomadas','campina_cordoba','campina_guadalete'],limitations=['Visual source-art-direction proposal, not complete geological/anthropogenic-feature certification.','Small engineered features within the sources still require avoidance in actual selected adaptation windows.','No-copy adaptation, connected-landform retention and actual-target checks remain mandatory.'])
 with (out/'READBACK.json').open('x') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
 print('proposal saved',flush=True)
