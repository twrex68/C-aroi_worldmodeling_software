"""Independent geodesic image registration, identity, saved pixels and exclusion arithmetic."""
import argparse,hashlib,json,sys,traceback,math
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Geod
from rasterio.features import rasterize
from rasterio.transform import Affine
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/di13';P=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();g=Geod(ellps='WGS84')
reg=read(D/'register_r2/out/REPORT.json');rep=read(D/'masks_r1/out/REPORT.json');z=np.load(D/'masks_r1/out/REVIEW.npz');old=np.load(P/'grid_r3/out/SCREENING.npz')
assert sha(R/rep['output']['path'])==rep['output']['sha256']
for k in old.files:assert np.array_equal(old[k],z[k],equal_nan=True),k
mir=read(D/'mirror_r1/out/REPORT.json')['requests'];features=read(D/'mirror_r1/out/catalogue/response.bin')['features'];usgs=read(P/'imagery_r1/out/FEATURES.json')+read(D/'recover_r1/out/missing_metadata/response.bin')['features'];assert len(features)==len(usgs)==80
for row in reg['joined_frames']:
 m=next(f['attributes'] for f in features if f['attributes']['OBJECTID']==row['cdfw_id']);u=next(f['attributes'] for f in usgs if f['attributes']['OBJECTID']==row['usgs_id']);assert m['Name'].rsplit('_',1)[0]==u['Name']==row['name'];assert row['date']==u['Name'][-8:] and m['LowPS']==u['resolution_value']==.6
pixel_count=0;raws=[]
for row in mir:
 if row.get('kind')=='export':
  source=row['image'];p=R/source['path'];assert sha(p)==source['sha256'];im=Image.open(p);im.verify();im=Image.open(p).convert('RGBA');arr=np.asarray(im);assert arr.shape==(row['height'],row['width'],4) and np.all(arr[:,:,3]==255);pixel_count+=arr.shape[0]*arr.shape[1];raws.append(dict(path=source['path'],sha256=source['sha256'],pixels=arr.shape[0]*arr.shape[1]))
for row in read(D/'fan_detail_r1/out/REPORT.json')['requests']:
 p=R/row['path'];assert sha(p)==row['sha256'];im=Image.open(p);im.verify();arr=np.asarray(Image.open(p).convert('RGBA'));assert arr.shape==(2750,1750,4) and np.all(arr[:,:,3]==255);pixel_count+=arr.shape[0]*arr.shape[1];raws.append(dict(path=row['path'],sha256=row['sha256'],pixels=arr.shape[0]*arr.shape[1]))
overview=next(x for x in mir if x['id']=='overview_native');pix=np.asarray(Image.open(R/overview['image']['path']).convert('RGBA'));e=overview['returned_extent'];h,w=pix.shape[:2];rr,cc=np.indices((1000,1000));xx=cc*50-24975;yy=24975-rr*50
def merc(x,y):
 az=np.degrees(np.arctan2(x,y));distance=np.hypot(x,y);lon,lat,_=g.fwd(np.full(x.shape,-116.95),np.full(y.shape,36.2),az,distance);return 6378137*np.radians(lon),6378137*np.log(np.tan(np.pi/4+np.radians(lat)/2))
def indices(x,y):
 mx,my=merc(x,y);c=np.floor((mx-e['xmin'])/(e['xmax']-e['xmin'])*w).astype(int);r=np.floor((e['ymax']-my)/(e['ymax']-e['ymin'])*h).astype(int);return r,c,(r>=0)&(r<h)&(c>=0)&(c<w)
r,c,inside=indices(xx,yy);rgba=pix[np.clip(r,0,h-1),np.clip(c,0,w-1)].copy();rgba[~inside]=0;assert np.array_equal(rgba,z['overview_rgba']);complete=np.ones((1000,1000),bool)
for ox,oy in ((-25,-25),(-25,25),(25,-25),(25,25)):
 r,c,valid=indices(xx+ox,yy+oy);complete&=valid;complete&=pix[np.clip(r,0,h-1),np.clip(c,0,w-1),3]==255
assert np.array_equal(complete,z['imagery_complete_cell_support']);assert (~inside).sum()==552 and (~complete).sum()==1002
geometries={};maxerr=0
details={x['id']:x for x in read(D/'fan_detail_r1/out/REPORT.json')['requests']}
for obs in rep['observations']:
 source=next(v for v in details.values() if v['sha256']==obs['source_image_sha256']);extent=source['returned_extent'];p=np.asarray(obs['preview_polygon']);mx=extent['xmin']+p[:,0]/1050*(extent['xmax']-extent['xmin']);my=extent['ymax']-p[:,1]/1650*(extent['ymax']-extent['ymin']);lon=np.degrees(mx/6378137);lat=np.degrees(2*np.arctan(np.exp(my/6378137))-np.pi/2);az,_,dist=g.inv(np.full(len(p),-116.95),np.full(len(p),36.2),lon,lat);az=np.radians(az);xy=np.column_stack([dist*np.sin(az),dist*np.cos(az)]);saved=np.asarray(obs['geometry']['coordinates'][0][:-1]);err=float(abs(xy-saved).max());assert err<.001;maxerr=max(err,maxerr);geometries.setdefault(obs['kind'],[]).append((obs['geometry'],1))
def dilate(m):
 p=np.pad(m,1);out=np.zeros_like(m)
 for r in range(3):
  for c in range(3):out|=p[r:r+1000,c:c+1000]
 return out
for kind,key in [('uncertain_toe_vegetation_saline_contact','toe_vegetation_hold'),('visible_road_corridor','visible_works_hold')]:
 m=rasterize(geometries[kind],out_shape=(1000,1000),transform=Affine(50,0,-25000,0,-50,25000),all_touched=True,dtype='uint8')>0;assert np.array_equal(dilate(m),z[key])
hold=z['quality_hold']|z['toe_vegetation_hold']|z['visible_works_hold']|~complete;core=old['alluvial_interior_after_known_holds']&~hold
assert np.array_equal(hold,z['known_partial_hold']) and np.array_equal(~hold,z['unqualified_landscape_context']) and np.array_equal(core,z['alluvial_after_review'])
for key in ('toe_vegetation_hold','visible_works_hold','image_edge_hold','known_partial_hold','unqualified_landscape_context','alluvial_after_review'):assert abs(z[key].sum()*.0025-rep[key+'_km2'])<1e-8
counts={}
for n in (20,80):
 count=sum(bool(core[r:r+n,c:c+n].all()) for r in range(0,1000-n+1,n) for c in range(0,1000-n+1,n));assert count==rep[f'complete_registered_{n*50}m_windows'];counts[str(n*50)]=count
out=dict(passed=True,joined_frame_identities=80,raw_image_pixels_verified=pixel_count,raw_images=raws,all_registered_study_cells=1000000,independent_geodesic_registration=True,full_cell_support_excluded=1002,full_cell_support_km2=float(complete.sum()*.0025),maximum_enclosure_coordinate_difference_m=maxerr,previous_source_arrays_unchanged=len(old.files),registered_complete_windows=counts,review_grid_sha256=sha(D/'masks_r1/out/REVIEW.npz'),source_admissions=0,newly_qualified_banks=0,limits=['Complete image decoding and registration are verified; complete works absence and exact fan profiles remain unqualified.','No generated-terrain or novelty acceptance.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
