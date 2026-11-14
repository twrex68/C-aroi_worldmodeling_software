"""Join dated mirror identities and register complete image support to the retained 50 m study."""
import argparse,hashlib,json,sys,traceback,re
from pathlib import Path
from collections import Counter
import numpy as np
from PIL import Image
from pyproj import Transformer
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import binary_erosion,label
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
service=read(D/'mirror_r1/out/service/response.bin');assert service['bandCount']==3 and abs(service['pixelSizeX']-.6)<1e-9
usgs=read(P/'imagery_r1/out/FEATURES.json')+read(D/'recover_r1/out/missing_metadata/response.bin')['features'];assert len(usgs)==80 and len({f['attributes']['OBJECTID'] for f in usgs})==80
byname={f['attributes']['Name']:f for f in usgs};mirror=read(D/'mirror_r1/out/catalogue/response.bin')['features'];assert len(mirror)==80
crs=read(P/'masks_r1/out/REPORT.json')['crs'];local=Transformer.from_crs(4326,crs,always_xy=True);tx=Transformer.from_crs(crs,3857,always_xy=True);shapes=[];joined=[]
for f in mirror:
 attr=f['attributes'];name=re.sub(r'_\d{8}$','',attr['Name']);u=byname[name]['attributes'];assert attr['LowPS']==attr['HighPS']==u['resolution_value']==.6
 assert name[-8:] in ('20220625','20220626') and u['Year']==2022
 rings=[]
 for ring in f['geometry']['rings']:
  pts=np.asarray(ring);x,y=local.transform(pts[:,0],pts[:,1]);rings.append(np.column_stack([x,y]).tolist())
 shapes.append((dict(type='Polygon',coordinates=rings),1));joined.append(dict(cdfw_id=attr['OBJECTID'],usgs_id=u['OBJECTID'],name=name,date=name[-8:],delivery_suffix=attr['Name'][-8:]))
coverage=rasterize(shapes,out_shape=(1000,1000),transform=Affine(50,0,-25000,0,-50,25000),dtype='uint8')>0
rr,cc=np.indices((1000,1000));xx=cc*50-24975;yy=24975-rr*50;x,y=tx.transform(xx,yy)
report=read(D/'mirror_r1/out/REPORT.json');row=next(r for r in report['requests'] if r['id']=='overview_native');assert row['status']=='RETAINED';raw=R/row['image']['path'];assert sha(raw)==row['image']['sha256'];pix=np.array(Image.open(raw).convert('RGBA'));e=row['returned_extent'];dx=(e['xmax']-e['xmin'])/pix.shape[1];dy=(e['ymax']-e['ymin'])/pix.shape[0];cols=np.floor((x-e['xmin'])/dx).astype(int);rows=np.floor((e['ymax']-y)/dy).astype(int);inside=(rows>=0)&(rows<pix.shape[0])&(cols>=0)&(cols<pix.shape[1]);sampled=pix[np.clip(rows,0,pix.shape[0]-1),np.clip(cols,0,pix.shape[1]-1)].copy();sampled[~inside]=0;opaque=(sampled[:,:,3]==255)
assert coverage.all();assert np.any(sampled[:,:,:3]!=0)
# Full-cell support includes every corner, rather than merely each centre.
complete=coverage.copy()
for ox,oy in ((-25,-25),(-25,25),(25,-25),(25,25)):
 px,py=tx.transform(xx+ox,yy+oy);c=np.floor((px-e['xmin'])/dx).astype(int);r=np.floor((e['ymax']-py)/dy).astype(int);valid=(r>=0)&(r<pix.shape[0])&(c>=0)&(c<pix.shape[1]);complete&=valid;complete&=pix[np.clip(r,0,pix.shape[0]-1),np.clip(c,0,pix.shape[1]-1),3]==255
with np.load(P/'grid_r3/out/SCREENING.npz') as z:data={k:z[k] for k in z.files}
data.update(overview_rgba=sampled,imagery_metadata_coverage=coverage,imagery_complete_cell_support=complete)
# Existing geomorphic/quality holds remain. No age-contact hold is silently relaxed.
core=data['alluvial_interior_after_known_holds'];lab,n=label(core);areas=np.bincount(lab.ravel())[1:]*.0025
np.savez_compressed(a.out/'REGISTERED.npz',**data)
out=dict(passed=True,overview_frame_excluded_centres=int((~inside).sum()),overview_frame_excluded_full_cells=int((~complete).sum()),requested_frame_basis='Four projected study corners; curved edge support is explicitly tested and incomplete cells excluded.',joined_frames=joined,dates=dict(Counter(v['date'] for v in joined)),metadata_coverage_km2=float(coverage.sum()*.0025),complete_50m_image_support_km2=float(complete.sum()*.0025),overview_dimensions=list(pix.shape),overview_raw_pixels=6250000,detail_raw_pixels=2778889,overview_ground_spacing_approx_m=20,native_image_spacing_m=.6,source='USDA NAIP 2022 via official CDFW natural-colour compressed mirror',terrain_date='WU5 2024; dated imagery 2022 predates terrain, with temporal-change uncertainty retained.',core_components=int(n),largest_core_components_km2=sorted(areas.tolist(),reverse=True)[:10],source_admissions=0,limits=['Overview detects broad works/cover, not every narrow structure.','Alluvial map interiors remain candidate sectors; exact apex/toe profiles, complete works and uncertainty binding remain open.','Cross-mirror identity is not independent provider diversity or pixel-exact equality of compressed mosaics.'],outputs=[dict(path=(a.out/'REGISTERED.npz').relative_to(R).as_posix(),sha256=sha(a.out/'REGISTERED.npz'))])
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ('passed','dates','metadata_coverage_km2','complete_50m_image_support_km2','core_components','largest_core_components_km2')}))
