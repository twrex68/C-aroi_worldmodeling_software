"""Independent saved-mask, raw-image, registration and custody checks.
Use disk dilation rather than the producer's EDT, direct coordinate indexing
rather than reprojection, and a common registered occupancy grid for no reuse.
This verifies implementation, not scientific completeness of dated evidence.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
import rasterio
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import binary_dilation,binary_erosion,label
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);ap.add_argument('--report',type=Path,required=True);a=ap.parse_args();O=a.out;O.mkdir()
report=read(a.report);current=read(B/'spain_confirmation_20261111/out/APPROVAL.json')
assert sha(R/current['base_approval']['path'])==current['base_approval']['sha256'];uruguay=read(R/current['base_approval']['path'])
assert sha(R/uruguay['base_approval']['path'])==uruguay['base_approval']['sha256'];base=read(R/uruguay['base_approval']['path'])
assert sha(Path(base['mask_path']))==base['mask_sha256'];original=np.load(base['mask_path'])
assert {k:int(original[k+'_proposed'].sum())/1600 for k in base['source_areas_km2']}==base['source_areas_km2']
for add in current['additions']+[uruguay['addition']]:
    assert sha(R/add['mask_path'])==add['mask_sha256'] and sha(R/add['grid_path'])==add['grid_sha256']
refs=read(B/'qualification_screen_20261110/out/READBACK.json')['references']
for ref in refs:assert sha(Path(ref['grid']))==ref['grid_sha256']
def disk(r):
    y,x=np.ogrid[-r:r+1,-r:r+1];return x*x+y*y<=r*r
def dilate(x,r):return binary_dilation(x,structure=disk(r))
occupancy={};checked=[]
for row in report['results']:
    assert sha(R/row['grid_path'])==row['grid_sha256'] and sha(R/row['masks'])==row['masks_sha256']
    with np.load(R/row['masks']) as f:m={k:f[k] for k in f.files}
    with rasterio.open(R/row['grid_path']) as ds:z=ds.read(1);t=ds.transform;valid=ds.read_masks(1)>0
    assert list(t)==row['transform'] and ds.crs.to_string()==row['crs']
    cuts=[('prior_grid_50m',dilate(m['prior_grid'],2)),('manual_100m',dilate(m['manual'],4)),
        ('water_wetland_150m',dilate(m['standingwater']|m['wetland'],6)),('partial_roads_100m',dilate(m['roadlink'],4)),
        ('nonpositive_150m',dilate((z<=0)|~valid,6)),('coherent_dark_75m',dilate(m['dark'],3)),('fine_bright_75m',dilate(m['bright'],3)),
        ('image_edge_100m',~binary_erosion(m['coverage'],structure=disk(4),border_value=0))]
    expected=np.ones(z.shape,bool)
    for key,cut in cuts:
        assert np.array_equal(cut,m[key]),(row['id'],key)
        assert int((expected&cut).sum())/1600==row['removed_sequential_km2'][key]
        expected&=~cut
    groups,n=label(expected,np.ones((3,3),bool));sizes=np.bincount(groups.ravel());small=sizes<1600;small[0]=False
    assert np.array_equal(small[groups],m['fragments_under_1km2']);expected&=~small[groups]
    assert np.array_equal(expected,m['proposed_addition']) and int(expected.sum())/1600==row['proposed_addition_km2']
    assert abs(sum(row['removed_sequential_km2'].values())+row['proposed_addition_km2']-z.size/1600)<1e-9
    assert valid[expected].all() and np.all(z[expected]>0)
    rr,cc=np.nonzero(expected);name=row['source'];ref=next(r for r in refs if r['id']==name)
    tr=Transformer.from_crs(row['crs'],ref['crs_wkt'],always_xy=True);ot=ref['transform'];old=original[name+'_proposed'];witnesses=0
    prior=next(v for v in current['additions'] if v['source_id']==name)
    with rasterio.open(R/prior['grid_path']) as old_ds:l,b,r,n=old_ds.bounds
    for dx,dy in ((.5,.5),(0,0),(0,1),(1,0),(1,1)):
        xx=t.c+(cc+dx)*25;yy=t.f-(rr+dy)*25
        assert not ((xx>=l)&(xx<=r)&(yy>=b)&(yy<=n)).any()
        x,y=tr.transform(xx,yy);ox=np.floor((x-ot[2])/ot[0]).astype(int);oy=np.floor((y-ot[5])/ot[4]).astype(int)
        inside=(ox>=0)&(oy>=0)&(ox<old.shape[1])&(oy<old.shape[0]);assert not old[oy[inside],ox[inside]].any();witnesses+=len(rr)
    # Exact 25 m phase and global indices make overlaps between new strips explicit.
    oldset=occupancy.setdefault(name,set());xcell=np.rint((t.c+(cc+.5)*25)/25).astype(np.int64);ycell=np.rint((t.f-(rr+.5)*25)/25).astype(np.int64)
    keys=set((ycell*1000000+xcell).tolist());assert len(keys)==len(rr) and not oldset.intersection(keys);oldset.update(keys)
    count=0
    for imrow in row['images']:
        assert sha(R/imrow['path'])==imrow['sha256']
        with Image.open(R/imrow['path']) as im:rgb=np.asarray(im.convert('RGB'))
        maximum=rgb.max(axis=2);labs,n=label(maximum<55);sizes=np.bincount(labs.ravel());coherent=sizes>=40;coherent[0]=False
        sy,sx=np.nonzero(coherent[labs]|(maximum>=200)|(maximum<5));west,south,east,north=imrow['bounds_utm']
        ix=np.floor((west+(sx+.5)*5-t.c)/25).astype(int);iy=np.floor((t.f-north+(sy+.5)*5)/25).astype(int)
        assert not expected[iy,ix].any();count+=len(ix)
    checked.append(dict(id=row['id'],area_km2=row['proposed_addition_km2'],old_frame_corner_and_centre_witnesses=witnesses,raw_flag_centres=count,masks_sha256=row['masks_sha256']))
providers=dict(current['provider_areas_km2']);providers['Spain IGN/CNIG']+=report['proposed_addition_km2']
result=dict(passed=True,results=checked,original_masks_and_grids_unchanged=True,no_overlap_with_original_or_prior_spanish_masks=True,no_overlap_between_new_masks=True,
    current_admitted_km2=current['admitted_area_km2'],proposed_addition_km2=report['proposed_addition_km2'],hypothetical_provider_areas_km2=providers,
    hypothetical_usgs_percent=100*providers['USGS 3DEP']/sum(providers.values()),newly_admitted_km2=0,layouts=0,
    limitations='Custody and arithmetic proof only. Dated/partial inputs and survey limitations remain; target selection losses and no-copy adaptation remain unverified.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result))
