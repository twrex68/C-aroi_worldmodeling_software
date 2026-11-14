"""Independent saved-population, scanline and reversed-source grid checks."""
import argparse,hashlib,json,struct,zipfile,math,sys,traceback
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.warp import reproject,Resampling
from rasterio.transform import Affine
from pyproj import Transformer,Geod
from scipy.ndimage import maximum_filter,minimum_filter
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/dq13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=read(D/'masks_r1/out/REPORT.json');corrected=read(D/'grid_r3/out/REPORT.json');fs=read(D/'masks_r1/out/FEATURES.json');z=np.load(D/'grid_r3/out/SCREENING.npz');rawreq=read(D/'acquire_r1/out/REPORT.json')['requests'];geod=Geod(ellps='WGS84');T=Affine(*report['transform'][:6]);coordinate_error=0;vertices=0
assert sha(R/corrected['output']['path'])==corrected['output']['sha256']
for f in report['outputs']:assert sha(R/f['path'])==f['sha256']
with ExitStack() as stack:
 sources=[stack.enter_context(rasterio.open(R/h['path'])) for h in reversed(report['native_headers'])]
 for h in report['native_headers']:assert sha(R/h['path'])==h['sha256']
 native,tr=merge(sources,bounds=corrected['native_crop_bounds'],method='first',nodata=float('nan'),dtype='float32');assert np.isfinite(native).all();assert hashlib.sha256(native[0].tobytes()).hexdigest()==corrected['native_crop_sha256']
 assert np.max(np.abs(np.asarray(list(tr))-corrected['native_crop_transform']))<1e-10;tr=Affine(*corrected['native_crop_transform'][:6])
 dest=np.full((1300,1300),np.nan,'float32');reproject(native[0],dest,src_transform=tr,src_crs=4269,dst_transform=Affine(*report['context_transform'][:6]),dst_crs=report['crs'],src_nodata=np.nan,dst_nodata=np.nan,resampling=Resampling.average,num_threads=1)
 assert np.array_equal(dest,z['context_height_m']) and np.array_equal(dest[150:1150,150:1150],z['height_m']);assert (dest>=native.min()).all() and (dest<=native.max()).all()
def source_layer(name):
 if name=='geology':
  with zipfile.ZipFile(D/'context_r1/out/geology_archive/response.bin') as ar:
   stem=next(n[:-4] for n in ar.namelist() if n.endswith('dvjQ_poly.shp'));return ar.read(stem+'.shp'),ar.read(stem+'.dbf')
 return tuple((R/next(x['path'] for x in rawreq if x['id']==name+'_'+ext)).read_bytes() for ext in ('shp','dbf'))
def dbrows(b):
 count=int.from_bytes(b[4:8],'little');head=int.from_bytes(b[8:10],'little');length=int.from_bytes(b[10:12],'little');cols=[]
 for p in range(32,head-1,32):
  if b[p]==13:break
  cols.append((b[p:p+11].split(b'\0')[0].decode(),b[p+16]))
 result=[]
 for i in range(count):
  p=head+i*length;assert b[p]==32;pos=p+1;row={}
  for key,width in cols:row[key]=b[pos:pos+width].decode('cp1252').strip();pos+=width
  assert pos==p+length;result.append(row)
 return result
def scan(rings):
 m=np.zeros((1000,1000),bool)
 for ring in rings:
  pts=np.asarray(ring);p,q=pts[:-1],pts[1:];lo=max(0,math.ceil((24975-pts[:,1].max())/50));hi=min(1000,math.floor((24975-pts[:,1].min())/50)+1)
  for row in range(lo,hi):
   yy=24975-row*50;sel=(p[:,1]>yy)!=(q[:,1]>yy);x=np.sort(p[sel,0]+(yy-p[sel,1])*(q[sel,0]-p[sel,0])/(q[sel,1]-p[sel,1]));assert len(x)%2==0
   for left,right in zip(x[::2],x[1::2]):
    c0=max(0,min(1000,math.ceil((left+24975)/50)));c1=max(0,min(1000,math.ceil((right+24975)/50)));m[row,c0:c1]^=True
 return m
full_masks={};counts={}
for group in report['groups']:
 name=group['id'];shp,dbf=source_layer(name);assert hashlib.sha256(shp).hexdigest()==group['shp_sha256'] and hashlib.sha256(dbf).hexdigest()==group['dbf_sha256'];rows=dbrows(dbf);items=[f for f in fs if f['layer']==name];assert len(rows)==len(items)==group['count'];to_geo=Transformer.from_crs(group['native_crs'],4326,always_xy=True);p=100;label=np.zeros((1000,1000),'uint16')
 for index,(props,f) in enumerate(zip(rows,items)):
  assert props==f['properties'] and f['index']==index;length=int.from_bytes(shp[p+4:p+8],'big')*2;p+=8;end=p+length;assert int.from_bytes(shp[p:p+4],'little')==5
  nr=int.from_bytes(shp[p+36:p+40],'little');nv=int.from_bytes(shp[p+40:p+44],'little');offset=[int.from_bytes(shp[p+44+i*4:p+48+i*4],'little') for i in range(nr)]+[nv];xy=np.array(struct.unpack_from('<'+str(2*nv)+'d',shp,p+44+nr*4)).reshape(-1,2);assert nr==len(f['geometry']['coordinates'])
  for lo,hi,saved in zip(offset,offset[1:],f['geometry']['coordinates']):
   v=xy[lo:hi];lon,lat=to_geo.transform(v[:,0],v[:,1]);az,_,dist=geod.inv(np.full(len(v),-116.95),np.full(len(v),36.2),lon,lat);az=np.deg2rad(az);expected=np.column_stack([dist*np.sin(az),dist*np.cos(az)]);error=float(np.max(np.abs(expected-np.asarray(saved))));coordinate_error=max(error,coordinate_error);assert error<.001;vertices+=len(v)
  p=end
  # Separate scanline fill verifies complete centre masks, including polygon holes.
  m=scan(f['geometry']['coordinates']);label[m]=report['geology_unit_codes'][props['UNIT']] if name=='geology' else 1
 assert p==len(shp);counts[name]=len(items);full_masks[name]=label
 if name=='geology':assert np.array_equal(label,z['geology_unit']) and np.array_equal(label>0,z['geology_coverage'])
 elif name=='work_unit_index':assert np.array_equal(label>0,z[name]) and (label==1).all()
 else:
  assert not ((label>0)&~z[name]).any()
  burned=rasterize([(f['geometry'],1) for f in items],out_shape=(1000,1000),transform=T,all_touched=True,dtype='uint8')>0;assert np.array_equal(burned,z[name]);assert np.array_equal(maximum_filter(burned,size=3,mode='constant').astype(bool),z[name+'_hold'])
edge=maximum_filter(full_masks['geology'],size=3)!=minimum_filter(full_masks['geology'],size=3);assert np.array_equal(maximum_filter(edge,size=7,mode='constant',cval=1),z['geology_contact_hold'])
quality=z['low_confidence_polygons_hold']|z['snow_extent_polygon_hold']|z['temporal_polygon_hold']|~z['work_unit_index'];assert np.array_equal(quality,z['quality_hold'])
codes=report['geology_unit_codes'];alluvial=np.isin(full_masks['geology'],[codes[k] for k in ('Qao','Qai','Qay','Qayo','Qayy','QTa')]);interior=alluvial&~z['geology_contact_hold']&~quality
assert np.array_equal(alluvial,z['mapped_alluvial_candidate']) and np.array_equal(interior,z['alluvial_interior_after_known_holds'])
for key,area in report['masks_km2'].items():assert abs(float(z[key].sum()*.0025)-area)<1e-8
img=read(D/'imagery_r1/out/FEATURES.json');mask=np.zeros((1000,1000),bool);tx=Transformer.from_crs(4326,report['crs'],always_xy=True)
for f in img:
 rings=[]
 for ring in f['geometry']['rings']:
  v=np.asarray(ring);x,y=tx.transform(v[:,0],v[:,1]);rings.append(np.column_stack([x,y]))
 mask|=scan(rings)
assert np.array_equal(mask,np.load(D/'image_screen_r1/out/COVERAGE.npz')['metadata_coverage'])
out=dict(passed=True,native_grid_cells_verified=1690000,study_grid_cells_verified=1000000,native_order_independent_mosaic=True,native_overlap_max_difference_m=0,vector_populations=counts,vector_vertices=vertices,max_geodesic_coordinate_difference_m=coordinate_error,independent_centre_masks=5,all_touched_quality_masks_recomputed=3,imagery_metadata_frames=60,imagery_metadata_coverage_km2=float(mask.sum()*.0025),imagery_pixels_verified=0,screening_grid_sha256=sha(D/'grid_r3/out/SCREENING.npz'),provenance_verifier_sha256=sha(D/'provenance_verify_r1/out/VERIFY.json'),source_admissions=0,newly_qualified_banks=0,limits=['Average rewarp uses the same GDAL implementation but independently reversed native assembly; vector centre fill uses a separate scanline algorithm.','No imagery pixels: works, vegetation, local fan-sector boundaries and measurement uncertainty remain open.','Contact hold is a three-cell dilation beyond detected boundary pixels, not a measured 150 m position-error bound.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
