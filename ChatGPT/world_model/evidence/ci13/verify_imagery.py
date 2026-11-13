"""Independently check resumed image pixels and conservative study coverage."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
D=a.root/'ChatGPT/world_model/evidence/ci13';old=a.root/'ChatGPT/world_model/evidence/sa13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=read(D/'imagery_r1/out/REPORT.json');prior=read(old/'canterbury_cogs_r2/out/REPORT.json')
receipt=read(D/'imagery_r1_owner.result.json');assert receipt['exit_code']==0 and receipt['accounting']['active_processes']==0
assert sha(old/'canterbury_cogs_r2/out/REPORT.json')==report['prior_report_sha256']
assert report['qualified_examples']==report['new_layouts']==report['terrain_attempts']==0
assert not report['native_whole_file_checksums_verified']
with rasterio.open(a.root/prior['image_path']) as ds:previous=ds.read();prev_t=ds.transform
assert sha(a.root/prior['image_path'])==prior['image_sha256']==report['prior_image_sha256']
with rasterio.open(a.root/report['image_path']) as ds:
    rgba=ds.read();t=ds.transform;assert ds.crs.to_epsg()==2193 and t==prev_t
with np.load(D/'imagery_r1/out/canterbury_image_owner.npz') as data:owner=data['owner']
assert rgba.shape==previous.shape and rgba.shape[1:]==owner.shape
assert sha(a.root/report['image_path'])==report['image_sha256']
assert np.array_equal(rgba[3],(owner>0).astype(np.uint8)*255)
assert np.array_equal(rgba[:,previous[3]>0],previous[:,previous[3]>0])
assert not rgba[:3,:, :][:,owner==0].any()
assert np.count_nonzero(owner)==report['covered_pixels']
assert report['added_pixels']==np.count_nonzero(owner)-np.count_nonzero(previous[3])
with rasterio.open(a.root/report['raw_png_path']) as ds:assert np.array_equal(ds.read(),rgba)
assert sha(a.root/report['raw_png_path'])==report['raw_png_sha256']
collection=read(a.root/'ChatGPT/world_model/evidence/sq13/metadata_r1/out/canterbury_2024_collection.json')
expected={Path(r['href']).stem:r['file:checksum'][4:] for r in collection['links'] if r['rel']=='item'}
read_by_id={r['id']:r for r in report['tiles'] if r['status']=='READ'}
assert len(read_by_id)==sum(r['status']=='READ' for r in report['tiles'])
assert report['complete_request_set']==(len(read_by_id)==report['candidate_tiles'])
tx=Transformer.from_crs(4326,2193,always_xy=True)
checked_new=checked_old=checked_pixels=0
for index,m in enumerate(report['metadata'],1):
    if m['status']!='VERIFIED':assert not (owner==index).any();continue
    p=a.root/m['metadata_path'];assert sha(p)==m['metadata_sha256']==expected[m['id']]
    obj=read(p);assert obj['id']==m['id']
    xy=np.array([tx.transform(*v) for v in obj['geometry']['coordinates'][0]])
    bounds=np.array([xy[:,0].min(),xy[:,1].min(),xy[:,0].max(),xy[:,1].max()])
    assert np.max(abs(bounds-np.array(m['inferred_bbox'])))<1
    if m['reused']:checked_old+=1
    else:checked_new+=1
    row=read_by_id.get(m['id']);rr,cc=np.where(owner==index)
    if row is None:assert not len(rr);continue
    west,south,east,north=m['inferred_bbox'];xs=t.c+(cc+.5)*25;ys=t.f-(rr+.5)*25
    assert np.all((xs>west)&(xs<east)&(ys>south)&(ys<north))
    assert len(rr)==row['contributed_pixels']
    if not row['reused']:
        p=a.root/row['tile_path'];assert sha(p)==row['tile_sha256']
        with np.load(p) as data:rgb=data['rgb'];valid=data['valid']
        assert rgb.shape==(3,144,96) and valid.shape==(144,96) and valid.dtype==bool
        sr=np.floor((north-ys)/25).astype(int);sc=np.floor((xs-west)/25).astype(int)
        assert valid[sr,sc].all() and np.array_equal(rgba[:3,rr,cc],rgb[:,sr,sc])
    else:assert np.all(previous[3,rr,cc]==255)
    checked_pixels+=len(rr)
assert checked_pixels==report['covered_pixels']
# Diagnostic complete-footprint coverage on the retained 50 m study grid.
# Use the enclosing image-pixel rectangle of four corners and four edge
# midpoints, padded 5 cm. This reports overview support, never native imagery
# eligibility or georeferencing accuracy. Original terrain remains untouched.
roles=read(old/'roles_r2/out/REPORT.json')['sources'][0]
assert roles['id']=='canterbury_foothills'
assert sha(a.root/roles['source_grid'])==roles['source_grid_sha256']
with np.load(old/'roles_r2/out/canterbury_foothills_role_screen.npz') as data:
    study=data['numeric_study'];labels=data['mapped_role'];interior=data['mapped_interior']
indices=np.flatnonzero(study);r,c=np.unravel_index(indices,study.shape);st=roles['transform']
proj=Transformer.from_crs(roles['source_crs'],2193,always_xy=True)
xlo=np.full(len(r),np.inf);xhi=np.full(len(r),-np.inf);ylo=xlo.copy();yhi=xhi.copy()
for dr,dc in ((0,0),(0,.5),(0,1),(.5,0),(.5,1),(1,0),(1,.5),(1,1)):
    x,y=proj.transform(st[2]+(c+dc)*50,st[5]-(r+dr)*50)
    xlo=np.minimum(xlo,x);xhi=np.maximum(xhi,x);ylo=np.minimum(ylo,y);yhi=np.maximum(yhi,y)
c0=np.floor((xlo-.05-t.c)/25).astype(int);c1=np.ceil((xhi+.05-t.c)/25).astype(int)
r0=np.floor((t.f-yhi-.05)/25).astype(int);r1=np.ceil((t.f-ylo+.05)/25).astype(int)
h,w=owner.shape;within=(c0>=0)&(c1<=w)&(r0>=0)&(r1<=h)
cc0=np.clip(c0,0,w);cc1=np.clip(c1,0,w);rr0=np.clip(r0,0,h);rr1=np.clip(r1,0,h)
integral=np.pad((owner>0).astype(np.int32),((1,0),(1,0))).cumsum(0).cumsum(1)
counts=integral[rr1,cc1]-integral[rr0,cc1]-integral[rr1,cc0]+integral[rr0,cc0]
covered=within&(counts==(r1-r0)*(c1-c0))
coverage=np.zeros(study.shape,bool);coverage.ravel()[indices]=covered
np.savez_compressed(a.out/'canterbury_50m_overview_support.npz',numeric_study=study,complete_overview_support=coverage)
rows=[]
for role in roles['roles']:
    eligible=interior&(labels==role['role_code']);n=int((eligible&coverage).sum())
    rows.append(dict(role=role['role'],mapped_interior_cells=int(eligible.sum()),overview_supported_cells=n,
        projected_overview_supported_km2=n/400,qualified=False))
result=dict(passed=True,metadata_reused=checked_old,metadata_new=checked_new,metadata_verified=checked_old+checked_new,
    image_tiles_read=len(read_by_id),unread_candidate_tiles=report['unread_candidate_tiles'],
    complete_request_set=report['complete_request_set'],previous_pixels_exact=True,
    independently_checked_image_pixels=checked_pixels,image_total_pixels=h*w,
    overview_pixel_fraction=checked_pixels/(h*w),study_cells=len(indices),
    complete_overview_study_cells=int(covered.sum()),projected_overview_study_km2=float(covered.sum())/400,
    uncovered_study_cells=int((~covered).sum()),roles=rows,
    study_coverage_is_padded_bounding_pixel_diagnostic=True,source_position_accuracy_unresolved=True,
    native_whole_file_checksums_verified=False,imagery_screening_complete=False,
    qualified_examples=0,qualified_banks=0,admitted_area_km2=0,full_lp_plate_held=True)
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
