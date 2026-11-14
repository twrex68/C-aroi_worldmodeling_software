"""Independent image identities, geodesic coordinates, full-cell support and hold readback."""
import argparse,json,hashlib,sys,traceback
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Geod
from rasterio.features import rasterize
from rasterio.transform import Affine
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fd13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(D/'sector_r1/out/REPORT.json');z=np.load(R/r['output']['path']);assert sha(R/r['output']['path'])==r['output']['sha256']
total=0
for im in r['images']:
 p=R/im['path'];assert sha(p)==im['sha256'];pic=Image.open(p);pic.verify();pix=np.asarray(Image.open(p).convert('RGBA'))
 assert pix.shape==(im['height'],im['width'],4) and np.all(pix[:,:,3]==255);total+=pix.shape[0]*pix.shape[1]
new=r['images'][1];cat=read(D/'usda_r1/out/catalogue/response.bin')['features'];byid={f['attributes']['OBJECTID']:f for f in cat}
for ident in new['locked_ids']:
 att=byid[ident]['attributes'];assert att['Name'].endswith('20240615') and att['QQDATE']==1718409600000 and att['year_ts']==2024
assert len(new['locked_ids'])==4 and len(new['catalogue_overviews_excluded'])==8
e=new['returned_extent'];g=Geod(ellps='WGS84');rr,cc=np.indices((1000,1000));xx=cc*50-24975;yy=24975-rr*50;complete=np.ones((1000,1000),bool)
for ox,oy in ((-25,-25),(-25,25),(25,-25),(25,25)):
 x=xx+ox;y=yy+oy;lon,lat,_=g.fwd(np.full(x.shape,-116.95),np.full(y.shape,36.2),np.degrees(np.arctan2(x,y)),np.hypot(x,y))
 mx=6378137*np.radians(lon);my=6378137*np.log(np.tan(np.pi/4+np.radians(lat)/2));complete&=(mx>=e['xmin'])&(mx<e['xmax'])&(my>e['ymin'])&(my<=e['ymax'])
assert np.array_equal(complete,z['post_flood_complete_cell_support'])
maxerr=0
for obs in r['observations']:
 p=np.asarray(obs['preview_polygon']);mx=e['xmin']+p[:,0]/1600*(e['xmax']-e['xmin']);my=e['ymax']-p[:,1]/1422*(e['ymax']-e['ymin'])
 lon=np.degrees(mx/6378137);lat=np.degrees(2*np.arctan(np.exp(my/6378137))-np.pi/2);az,_,dist=g.inv(np.full(len(p),-116.95),np.full(len(p),36.2),lon,lat)
 xy=np.column_stack([dist*np.sin(np.radians(az)),dist*np.cos(np.radians(az))]);err=float(np.max(abs(xy-np.asarray(obs['geometry']['coordinates'][0][:-1]))));assert err<.001;maxerr=max(err,maxerr)
 burn=rasterize([(obs['geometry'],1)],out_shape=(1000,1000),transform=Affine(50,0,-25000,0,-50,25000),all_touched=True,dtype='uint8')>0
 if obs['id']!='fan_complex':
  pad=np.pad(burn,1);burn=np.zeros((1000,1000),bool)
  for y in range(3):
   for x in range(3):burn|=pad[y:y+1000,x:x+1000]
 assert np.array_equal(burn,z[obs['id']])
old=np.load(R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz')
holds=z['upper_channel']|z['middle_channel']|z['track_or_gully'];combined=old['known_partial_hold']|holds
sector=z['fan_complex']&complete&old['alluvial_after_review'];remaining=sector&~holds
assert np.array_equal(holds,z['new_observed_holds']) and np.array_equal(combined,z['combined_partial_holds'])
assert np.array_equal(sector,z['mapped_sector_before_new_holds']) and np.array_equal(remaining,z['mapped_sector_after_new_holds'])
for key,mask in [('post_flood_complete_cell_support',complete),('mapped_sector_before_new_holds',sector),('new_observed_holds',holds),('mapped_sector_after_new_holds',remaining),('total_partial_hold',combined),('remaining_unqualified_landscape_context',~combined),('remaining_unqualified_alluvial',old['alluvial_after_review']&~holds)]:assert abs(mask.sum()*.0025-r[key+'_km2'])<1e-8
out=dict(passed=True,raw_pixels_verified=total,locked_dated_source_frames=4,undated_overviews_excluded=8,all_study_cells_checked=1000000,
 maximum_coordinate_difference_m=maxerr,previous_holds_preserved=True,sector_report_sha256=sha(D/'sector_r1/out/REPORT.json'),sector_arrays_sha256=sha(R/r['output']['path']),
 qualified_examples=0,qualified_profiles=0,new_layouts=0,limits=['Coordinate and arithmetic oracle are independent; raster boundary burning reuses GDAL.',
 'Conservative visual enclosures are not exact fan boundaries or complete channel/works classification.'])
(a.out/'VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
