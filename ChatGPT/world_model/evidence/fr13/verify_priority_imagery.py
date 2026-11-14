"""Read all delivered pixels and register complete source cells independently."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import label
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/fr13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(D/'imagery_r1/out/REPORT.json');file=R/r['path'];assert sha(file)==r['sha256']
with Image.open(file) as im:
 im.load();arr=np.array(im.convert('RGBA'))
assert arr.shape==(2266,1600,4) and np.all(arr[:,:,3]==255)
catalogue=read(D/'imagery_r1/out/catalogue/response.bin')
actual={f['attributes']['OBJECTID']:f['attributes'] for f in catalogue['features']}
assert {v['OBJECTID'] for v in r['locked_frames']}=={14348,14350,14351,14353}
for v in r['locked_frames']:
 assert v==actual[v['OBJECTID']] and v['year_ts']==2024 and v['Name'].endswith('20240615') and v['QQDATE']==1718409600000
e=r['returned_extent'];meta=read(D/'imagery_r1/out/metadata/response.bin');assert meta['extent']==e
crs=read(R/'ChatGPT/world_model/evidence/dq13/masks_r1/out/REPORT.json')['crs']
tr=Transformer.from_crs(crs,4326,always_xy=True)
yy,xx=np.indices((1000,1000));x=xx*50-24975;y=24975-yy*50
coverage=np.ones(x.shape,bool);pitch=(e['xmax']-e['xmin'])/1600
# Independent spherical Mercator formula after local-grid to geographic conversion.
for dx,dy in ((-25,-25),(-25,25),(25,-25),(25,25)):
 lon,lat=tr.transform(x+dx,y+dy);mx=6378137*np.deg2rad(lon);my=6378137*np.log(np.tan(np.pi/4+np.deg2rad(lat)/2))
 coverage&=(mx>=e['xmin']+pitch)&(mx<e['xmax']-pitch)&(my>=e['ymin']+pitch)&(my<e['ymax']-pitch)
with np.load(R/'ChatGPT/world_model/evidence/fd13/sector_r1/out/SECTOR.npz') as f:s={k:f[k] for k in f.files}
with np.load(R/'ChatGPT/world_model/evidence/di13/masks_r1/out/REVIEW.npz') as f:fan=f['alluvial_after_review']&~s['new_observed_holds']
oldseen=s['post_flood_complete_cell_support'];missing=fan&~oldseen
components,_=label(missing,structure=np.ones((3,3),bool));target=components==61
assert target.sum()==7676 and coverage[target].all()
union=coverage|oldseen;newfan=fan&coverage&~oldseen
windows=[]
for row in range(0,1000,20):
 for col in range(0,1000,20):
  if (fan&union)[row:row+20,col:col+20].all():windows.append([row,col])
np.savez_compressed(a.out/'COVERAGE.npz',complete_50m_support=coverage,combined_post_2023_support=union)
result=dict(passed=True,pixels_verified=arr.shape[0]*arr.shape[1],registered_cells_checked=1000000,
 locked_frame_date='2024-06-15',source_spacing_m=.6,export_spacing_mercator_m=pitch,
 verified_priority_component_km2=float(target.sum()*.0025),
 new_complete_image_support_km2=float(coverage.sum()*.0025),
 additional_alluvial_dated_support_km2=float(newfan.sum()*.0025),
 total_alluvial_dated_support_km2=float((fan&union).sum()*.0025),
 remaining_alluvial_dated_gap_km2=float((fan&~union).sum()*.0025),
 complete_registered_1km_image_supported_alluvial_windows=windows,
 inspected=True,observations=['Coalescent fan lobes and incised/relict channels remain distinct.',
 'Vegetated toe and pale basin-floor margin are distinct neighboring roles.',
 'A narrow linear alignment crosses the toe margin; exact works/channel masks remain open.',
 'The detail does not include every apex and cannot establish complete radial fan profiles.'],
 source_admissions=0,qualified_banks=0,qualified_profiles=0,new_layouts=0,
 source_use='Relative context only. Image-supported windows are measurement opportunities, not eligible measurements.',
 next='Resolve channel, relict surface, vegetated toe and linear-works masks in the dated six-window sector before measurements; other candidate sectors still lack post-2023 coverage.',
 files=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in (file,D/'imagery_r1/out/REPORT.json',D/'imagery_r1/out/catalogue/response.bin',a.out/'COVERAGE.npz')])
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k.endswith('km2')}))
