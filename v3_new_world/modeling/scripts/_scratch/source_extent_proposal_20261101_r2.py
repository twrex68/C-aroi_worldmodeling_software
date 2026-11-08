"""Read-only broader-source proposal; never shaping admission.
REUSE CHECK: fine_gis_sampling_20261101 native anchors-v8 sampler; source
eligibility inspector's registered imagery; renderer v2. Existing six selections
remain exact. New surroundings require source review and qualification before use.
ALL terrain subclasses need 6-12 varied qualified GIS/image references before
and after shaping; broader footprints do not waive adaptation/no-copy checks.
"""
import os,json,hashlib,contextlib,io,zipfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import binary_erosion
from rasterio.transform import Affine,from_bounds
from rasterio.warp import reproject,Resampling
import c1_dem_anchors_v8 as A
import cearoi_render_v2 as RD
root=Path(os.environ['CEAROI_PROJECT']);ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'source_extent_proposal_20261101_r2';work=ev/'_w_source_extent_proposal_20261101_r2';out.mkdir();work.mkdir()
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
boxes=[[-8,-8,4,4],[-8,-4,4,8],[-4,-8,8,4],[-6,-6,6,6],[-4,-4,8,8],[2,-8,8,-2]]
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 try:
  ins=json.loads((ev/'source_eligibility_20261031/INSPECTION.json').read_text())
  oldr=json.loads((ev/'fine_gis_sampling_20261101/READBACK.json').read_text());oldp=ev/'fine_gis_sampling_20261101/sampled_sources.npz';assert sha(oldp)==oldr['payload_sha256']
  arrays={};rows=[];plates=[];font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
  with np.load(oldp) as old:
   for i,ref in enumerate(ins['references']):
    s=ref['spec'];ident=s['id'];vr=json.loads((Path(s['views'])/'READBACK.json').read_text());source=next(v['source'] for v in vr['views'] if v['key']==s['key'])
    z,geo=A.source_grid(source,18.,.025,{});assert z.shape==(720,720) and np.isfinite(z).all()
    t=Affine(*geo['target_transform'][:6]);yy,xx=np.indices(z.shape);east=(t.c+(xx+.5)*t.a)/1000;north=(t.f+(yy+.5)*t.e)/1000
    def mask(b):
     x0,y0,x1,y1=b;return (east>=x0)&(east<x1)&(north>=y0)&(north<y1)
    accepted=mask(s['include_boxes_km'][0]);proposed=mask(boxes[i]);assert np.all(proposed[accepted]);assert np.array_equal(z[accepted].astype('float32'),old[ident+'_25m'].ravel())
    ip=Path(s['imagery']);im=json.loads((ip/'manifest.json').read_text());ir=next(v for v in im['assets'] if v['id']==s['imagery_id']);archive=ip/s['imagery_archive'];assert sha(archive)==im['archive_sha256']
    with zipfile.ZipFile(archive) as bundle:raw=bundle.read(ir['member'])
    assert hashlib.sha256(raw).hexdigest()==ir['sha256']
    with Image.open(io.BytesIO(raw)) as pic:rgba=np.asarray(pic.convert('RGBA'))
    photo=np.zeros((4,720,720),np.uint8)
    for b in range(4):reproject(rgba[:,:,b],photo[b],src_transform=from_bounds(*ir['bbox_wgs84'],rgba.shape[1],rgba.shape[0]),src_crs='EPSG:4326',dst_transform=t,dst_crs=geo['target_crs_wkt'],resampling=Resampling.average)
    assert np.all(photo[3][proposed]==255)
    arrays[ident+'_height_m']=z.astype('float32');arrays[ident+'_accepted']=accepted;arrays[ident+'_proposed']=proposed
    terrain=RD.render(z,.025,exag=2.,shade_transfer=(0.,1.));rgb=photo[:3].transpose(1,2,0).copy()
    for arr in (terrain,rgb):
     arr[~proposed]=(arr[~proposed]*.4+255*.6).astype('uint8');arr[proposed&~binary_erosion(proposed,iterations=2)]=[0,190,220];arr[accepted&~binary_erosion(accepted,iterations=2)]=[235,0,155]
    if i%2==0:
     page=Image.new('RGB',(1520,1710),'white');d=ImageDraw.Draw(page)
     d.text((20,10),'Broader GIS source proposal | original six selections preserved | NOT target terrain',font=font,fill='black')
     d.text((20,42),'18 x 18 km, north up; native GIS sampled at 25 m; light 315/45, vertical x2, fixed shade [0,1].',font=small,fill='black')
     d.text((20,68),'Magenta = accepted 6 km square. Cyan = proposed surroundings. Imagery is a registered land-cover locator.',font=small,fill='black')
    top=105+(i%2)*795;lat,lon=geo['centre_latlon']
    d.text((20,top),f'{ident} | {lat:.4f}, {lon:.4f} | '+('UNCHANGED: scarp remains excluded' if i==5 else 'proposed 12 x 12 km footprint'),font=font,fill='black')
    page.paste(Image.fromarray(terrain),(20,top+34));page.paste(Image.fromarray(rgb),(780,top+34))
    d.line((20,top+770,220,top+770),fill='black',width=4);d.text((230,top+756),'5 km | '+s['imagery_note'],font=small,fill='black')
    rows.append(dict(id=ident,source=source,geometry=geo,imagery=ir,accepted_box_km=s['include_boxes_km'][0],proposed_box_km=boxes[i],accepted_cells=int(accepted.sum()),proposed_cells=int(proposed.sum()),new_area_km2=float((proposed&~accepted).sum()*.025**2),accepted_exact=True,limitations=s['limitations'],status='PROPOSAL_NOT_ADOPTED'))
    if i%2==1:
     p=out/f'proposal_{i//2+1}.png';page.save(p);plates.append(dict(path=str(p),sha256=sha(p)))
    print(ident,'native and imagery checked',flush=True)
  p=out/'source_context.npz'
  with p.open('xb') as f:np.savez_compressed(f,**arrays);f.flush();os.fsync(f.fileno())
  with np.load(p) as saved:
   for k,v in arrays.items():assert np.array_equal(saved[k],v)
  result=dict(status='BROADER_SOURCE_PROPOSAL_PENDING_REVIEW',references=rows,plates=plates,payload_sha256=sha(p),script_sha256=sha(__file__),renderer_sha256=sha(RD.__file__),sampler_sha256=sha(A.__file__),terrain_attempts=0,limitations=['New footprints not approved or bank-admitted.','No copied-feature, join, drainage or terrain acceptance inferred.','Imagery export spacing is not native accuracy.','Guadalete footprint unchanged; scarp excluded.'])
  with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
  print('PROPOSAL_SAVED',flush=True)
 except BaseException:
  import traceback;traceback.print_exc();raise
