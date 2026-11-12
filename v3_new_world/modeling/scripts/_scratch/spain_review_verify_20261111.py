"""Read saved exclusions independently, including raw-image and old-frame custody.

Reuse the prior verifier's separate dilation/pyproj approach. This is an
implementation check, not independent scientific threshold or accuracy proof.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import binary_dilation, binary_erosion, label
R=Path(__file__).resolve().parents[4]; B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser(); ap.add_argument('--out',type=Path,required=True)
out=ap.parse_args().out; out.mkdir()
report=read(B/'spain_review_masks_r2_20261111/out/REPORT.json')
approval_path=B/'uruguay_confirmation_20261111/out/APPROVAL.json'
assert sha(approval_path)=='0d433a3f2dc8e3515eef8e35f98f927eff8fdfaf568051a6089c5a6a32dc956a'
current=read(approval_path); base=read(R/current['base_approval']['path'])
assert sha(Path(base['mask_path']))==base['mask_sha256']; old=np.load(base['mask_path'])
assert {k:int(old[k+'_proposed'].sum())/1600 for k in base['source_areas_km2']}==base['source_areas_km2']
add=current['addition']; assert sha(R/add['mask_path'])==add['mask_sha256'] and sha(R/add['grid_path'])==add['grid_sha256']
refs=read(B/'qualification_screen_20261110/out/READBACK.json')['references']
images=read(B/'spain_review_context_finish_20261111/out/REPORT.json')['results']; checked=[]
def structure(radius):
 y,x=np.ogrid[-radius:radius+1,-radius:radius+1]; return x*x+y*y<=radius*radius
def dilate(x,r): return binary_dilation(x,structure=structure(r))
for row in report['results']:
 name=row['id']; assert sha(R/row['masks'])==row['masks_sha256']
 with np.load(R/row['masks']) as f: m={k:f[k] for k in f.files}
 src=row['source']; assert sha(R/src['path'])==src['sha256']
 with rasterio.open(R/src['path']) as ds: z=ds.read(1); t=ds.transform; valid=ds.read_masks(1)>0
 assert list(t)==row['transform'] and np.all(valid[m['proposed_addition']])
 cuts=[('prior_anchor_50m',dilate(m['anchor'],2)),('manual_100m',dilate(m['manual'],4)),
 ('water_wetland_150m',dilate(m['standingwater']|m['wetland'],6)),('partial_roads_100m',dilate(m['roadlink'],4)),
 ('nonpositive_150m',dilate((z<=0)|~valid,6)),('coherent_dark_75m',dilate(m['dark'],3)),
 ('fine_bright_75m',dilate(m['bright'],3)),('image_edge_100m',~binary_erosion(m['coverage'],structure=structure(4),border_value=0))]
 expected=np.ones(z.shape,bool)
 for key,cut in cuts:
  assert np.array_equal(cut,m[key]),key
  assert int((expected&cut).sum())/1600==row['removed_sequential_km2'][key]
  expected&=~cut
 groups,n=label(expected,np.ones((3,3),bool)); sizes=np.bincount(groups.ravel()); small=sizes<1600; small[0]=False
 assert np.array_equal(small[groups],m['fragments_under_1km2']); expected&=~small[groups]
 assert np.array_equal(expected,m['proposed_addition']) and int(expected.sum())/1600==row['proposed_addition_km2']
 assert abs(sum(row['removed_sequential_km2'].values())+row['proposed_addition_km2']-900)<1e-9
 # Project every proposed centre/corner into the original AEQD mask directly.
 ref=next(v for v in refs if v['id']==name); tr=Transformer.from_crs(row['crs'],ref['crs_wkt'],always_xy=True)
 rr,cc=np.nonzero(expected); ot=ref['transform']; witnesses=0
 for dx,dy in ((.5,.5),(0,0),(0,1),(1,0),(1,1)):
  x,y=tr.transform(t.c+(cc+dx)*25,t.f-(rr+dy)*25)
  ox=np.floor((x-ot[2])/ot[0]).astype(int); oy=np.floor((y-ot[5])/ot[4]).astype(int)
  inside=(ox>=0)&(oy>=0)&(ox<720)&(oy<720)
  assert not old[name+'_proposed'][oy[inside],ox[inside]].any(); witnesses+=len(rr)
 count=0
 for image in (v for v in images if v['source']==name and v['sampling_m']==5):
  assert sha(R/image['path'])==image['sha256']
  with Image.open(R/image['path']) as im: rgb=np.asarray(im.convert('RGB'))
  maximum=rgb.max(axis=2); groups,n=label(maximum<55); sizes=np.bincount(groups.ravel()); coherent=sizes>=40; coherent[0]=False
  sy,sx=np.nonzero(coherent[groups]|(maximum>=200)|(maximum<5))
  west,south,east,north=image['bounds_utm']
  ix=np.floor((west+(sx+.5)*5-t.c)/25).astype(int); iy=np.floor((t.f-north+(sy+.5)*5)/25).astype(int)
  assert not expected[iy,ix].any(); count+=len(ix)
 checked.append(dict(id=name,proposed_area_km2=row['proposed_addition_km2'],old_frame_witnesses=witnesses,raw_flag_centres_checked=count,masks_sha256=row['masks_sha256']))
providers=dict(current['provider_areas_km2']); providers['Spain IGN/CNIG']+=report['proposed_addition_km2']
result=dict(passed=True,saved_mask_dilation_checked=True,raw_image_registration_checked=True,original_mask_and_source_hashes_preserved=True,
 results=checked,current_provider_areas_km2=current['provider_areas_km2'],hypothetical_provider_areas_km2=providers,
 hypothetical_usgs_percent=100*providers['USGS 3DEP']/sum(providers.values()),current_admitted_km2=current['admitted_area_km2'],
 newly_admitted_km2=0,limitations='Custody and implementation evidence; dated/partial thematic inputs and scientific qualification limits remain.')
(out/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
