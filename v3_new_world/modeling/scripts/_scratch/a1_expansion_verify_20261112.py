"""Independent saved-mask, source-support and physical-footprint checks.
Use direct coordinate membership and disk dilation, not producer EDT cuts.
Raw-DEM witnesses bound saved averages by independent enclosing raw pixels.
"""
from pathlib import Path
import argparse,json,hashlib,sys,traceback
import numpy as np
from scipy.ndimage import binary_dilation,label,minimum_filter
from pyproj import Transformer,Geod
import rasterio
from PIL import Image
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
p=B/'a1_expansion_masks_20261112/out/REPORT.json';r=read(p);assert sha(R/r['grid'])==r['grid_sha256'] and sha(R/r['mask'])==r['mask_sha256']
with np.load(R/r['grid']) as f:z=f['height_m'];water=f['water'];old=f['old_view'];old_accepted=f['old_accepted']
with np.load(R/r['mask']) as f:m={k:f[k] for k in f.files}
yy,xx=np.indices(z.shape);east=(-32500+(xx+.5)*25)/1000;north=(32500-(yy+.5)*25)/1000
def boxes(rows):
    return np.logical_or.reduce([(east>=l)&(east<rr)&(north>=b)&(north<t) for l,b,rr,t in rows])
assert np.array_equal(boxes(r['include_boxes_km']),m['base']) and np.array_equal(boxes([a['bounds'] for a in r['exclude_boxes']]),m['manual'])
def disk(n):
    y,x=np.ogrid[-n:n+1,-n:n+1];return x*x+y*y<=n*n
expected=m['base'].copy()
for key,source,radius in [('manual_100m',m['manual'],4),('water_150m',water,6),('old_view_100m',old,4),('image_edge_150m',~m['coverage'],6)]:
    cut=binary_dilation(source,disk(radius));assert np.array_equal(cut,m[key]);assert int((expected&cut).sum())/1600==r['removed_sequential_km2'][key];expected&=~cut
groups,n=label(expected,np.ones((3,3),bool));sizes=np.bincount(groups.ravel());small=sizes<1600;small[0]=False;expected&=~small[groups]
assert np.array_equal(expected,m['proposed']) and expected.sum()/1600==r['proposed_area_km2'] and not (expected&old).any()
safe=minimum_filter(expected.astype(np.uint8),size=5,mode='constant')>0;assert safe.sum()/1600==r['safe_centre_km2']
inp=read(B/'a1_expansion_readback_20261112/out/INPUTS.json');im=inp['imagery'];assert sha(R/im['path'])==im['sha256']
to_geo=Transformer.from_crs(r['crs_wkt'],4326,always_xy=True);iy,ix=np.nonzero(expected);pick=np.linspace(0,len(iy)-1,1024,dtype=int);ys=iy[pick];xs=ix[pick]
lon,lat=to_geo.transform(east[ys,xs]*1000,north[ys,xs]*1000)
with Image.open(R/im['path']) as f:rgba=np.asarray(f.convert('RGBA'))
l,b,rr,t=im['bbox_wgs84'];cc=np.floor((lon-l)/(rr-l)*rgba.shape[1]).astype(int);rows=np.floor((t-lat)/(t-b)*rgba.shape[0]).astype(int);assert (rgba[rows,cc,3]==255).all()
with rasterio.open(B/'a1_expansion_acquire_20261112/out/dem/response.bin') as ds:
    assert ds.crs.to_epsg()==4326 and ds.shape==(4096,4096);raw=ds.read(1);inv=~ds.transform;witnesses=[]
    for y,x,lo,la in zip(ys,xs,lon,lat):
        c,v=inv*(lo,la);ri,ci=int(v),int(c);patch=raw[ri-3:ri+4,ci-3:ci+4];assert patch.shape==(7,7) and np.isfinite(patch).all() and patch.min()-.0001<=z[y,x]<=patch.max()+.0001
        witnesses.append([int(y),int(x),float(z[y,x]),float(patch.min()),float(patch.max())])
prior=read(B/'a1_expansion_readback_20261112/out/REPORT.json')['prior'];assert sha(R/prior['grid_path'])==prior['grid_sha256'] and sha(R/prior['mask_path'])==prior['mask_sha256']
with np.load(R/prior['mask_path']) as f:assert np.array_equal(f[prior['mask_key']],old_accepted[300:2300,300:2300])
geod=Geod(ellps='WGS84');distances=[]
for row in read(B/'qualification_screen_20261110/out/READBACK.json')['references']:
    if row['id']=='kansas_west':continue
    la,lo=row['centre_latlon'];distance=geod.inv(-100.5,39.5,lo,la)[2]/1000;assert distance>150;distances.append(dict(source_id=row['id'],centre_distance_km=distance))
result=dict(passed=True,mask_report_sha256=sha(p),mask_sha256=r['mask_sha256'],proposed_area_km2=r['proposed_area_km2'],safe_centre_km2=r['safe_centre_km2'],original_source_unchanged=True,overlap_with_original_view_cells=0,raw_image_witnesses=1024,raw_dem_bound_witnesses=witnesses,other_source_distances=distances,actual_opaque_image_area_km2=int(m['coverage'].sum())/1600,layouts=0,newly_admitted_km2=0,limitations='Checks saved exclusions, registration and bounded raw DEM consistency; no local absolute-accuracy calibration, current subpixel feature survey, target no-copy proof or actual arrangement coverage.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:result[k] for k in ['passed','proposed_area_km2','safe_centre_km2','actual_opaque_image_area_km2']}))
