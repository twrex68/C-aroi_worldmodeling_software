"""Independent saved-response, mask and point-in-polygon checks; no network."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
D=a.root/'ChatGPT/world_model/evidence/sa13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
result=dict(passed=False,verified_responses=0,request_failures=[],sources=[],qualified_examples=0,admitted_area_km2=0)
for folder in ('us_r1','nz_discovery_r1','nz_sources_r1','us_partitioned_r1','mapping_routes_r1','mapping_complete_r1'):
    owner=read(D/(folder+'_owner.result.json'));assert owner['exit_code']==0 and owner['accounting']['active_processes']==0
    r=read(D/folder/'out/REPORT.json')
    for item in r['responses']:
        if item['status']=='RETAINED':
            p=a.root/item['path'];assert sha(p)==item['sha256'] and p.stat().st_size==item['bytes'];result['verified_responses']+=1
        elif item['status']=='FAILED':result['request_failures'].append(dict(job=folder,id=item['id'],failure=item['failure']))
def within_ring(x,y,ring):
    p=np.asarray(ring,float);inside=np.zeros(x.shape,bool)
    for i in range(len(p)-1):
        x1,y1=p[i,:2];x2,y2=p[i+1,:2]
        if y1==y2:continue
        inside^=((y1>y)!=(y2>y))&(x<(x2-x1)*(y-y1)/(y2-y1)+x1)
    return inside
def within_geom(x,y,g):
    answer=np.zeros(x.shape,bool)
    for poly in g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]:
        outer=np.asarray(poly[0],float)
        candidate=(x>=outer[:,0].min())&(x<=outer[:,0].max())&(y>=outer[:,1].min())&(y<=outer[:,1].max())
        idx=np.flatnonzero(candidate)
        if not len(idx):continue
        hit=np.zeros(len(idx),bool)
        for ring in poly:hit^=within_ring(x[idx],y[idx],ring)
        answer[idx]|=hit
    return answer
roles=read(D/'roles_r2/out/REPORT.json')
assert roles['qualified_examples']==roles['admitted_area_km2']==roles['qualified_banks']==0
for row in roles['sources']:
    assert not row['qualified'] and not row['positional_uncertainty_resolved'] and not row['imagery_exclusions_complete']
    features=[]
    for item in row['geology_inputs']:
        p=a.root/item['path'];assert sha(p)==item['sha256'];features.extend(read(p)['features'])
    records=read(D/'roles_r2/out'/(row['id']+'_role_features.json'))
    assert len(records)==len(features)==row['geology_features']
    assert all(x['positional_accuracy_m'] is None and not x['qualified'] for x in records)
    if row['id']=='canterbury_foothills':
        assert any(x['source_unit']=='Tt1' for x in records)
        assert all(x['role_code']==2 for x in records if x['source_unit'] in ('Tt1','YTt1'))
        assert all(x['role_code']==1 for x in records if x['source_unit'] in ('Q1f','Q2f','Q2-1f','lQf'))
        assert all(x['role_code']==6 for x in records if x['source_unit']=='water')
        assert all(x['role_code']==4 for x in records if x['source_unit'] in ('Q2a_ac','Q2a_bf','Q1t','Q2t'))
    grid=a.root/row['source_grid'];assert sha(grid)==row['source_grid_sha256']
    with np.load(D/'roles_r2/out'/(row['id']+'_role_screen.npz')) as data:
        study=data['numeric_study'];label=data['mapped_role'];edge=data['mapped_boundary_cells'];overlap=data['mapped_overlap_cells'];interior=data['mapped_interior']
    with rasterio.open(grid) as ds:
        z=ds.read(1);valid=(ds.read_masks(1)>0)&np.isfinite(z)&~np.isin(z,[-9999,-32768,-32767])
        native_complete=valid.reshape(valid.shape[0]//2,2,valid.shape[1]//2,2).sum(axis=(1,3))==4
    assert not np.any(study&~native_complete)
    assert np.array_equal(interior,study&~edge&~overlap&(label>0))
    assert study.sum()==row['numeric_study_cells'] and edge.sum()==row['mapped_boundary_cells'] and overlap.sum()==row['overlapping_polygon_cells']
    for area in row['roles']:
        n=int((interior&(label==area['role_code'])).sum())
        assert n==area['complete_mapped_interior_cells'] and abs(n/400-area['projected_mapped_interior_km2'])<1e-9
    # Direct ray intersections against saved geographic source polygons, with
    # no GDAL rasterizer or producer role-classification function.
    indices=np.flatnonzero(interior);sample=indices[np.linspace(0,len(indices)-1,2048,dtype=int)]
    rr,cc=np.unravel_index(sample,study.shape);t=row['transform']
    x,y=Transformer.from_crs(row['source_crs'],4326,always_xy=True).transform(t[2]+(cc+.5)*50,t[5]-(rr+.5)*50)
    observed=np.zeros(len(x),np.uint8);hits=np.zeros(len(x),np.uint16)
    for f,r in zip(features,records):
        assert f.get('id')==r['feature_id']
        inside=within_geom(x,y,f['geometry']);hits+=inside;observed[inside]=r['role_code']
    assert np.all(hits==1) and np.array_equal(observed,label.ravel()[sample]),row['id']
    result['sources'].append(dict(id=row['id'],native_support_cells=int(study.sum()),geology_features=len(features),independent_geographic_points=len(x),mapped_area_totals_match=True))
first=read(D/'canterbury_cogs_r1/out/REPORT.json')
assert first['covered_pixels']==0 and all(r['status']=='FAILED' and 'FileNotFoundError' in r['failure'] for r in first['metadata'])
cog=read(D/'canterbury_cogs_r2/out/REPORT.json')
assert not cog['complete_request_set'] and cog['candidate_tiles']==345
for m in cog['metadata']:
    assert m['status']=='VERIFIED'
    p=a.root/m['metadata_path'];assert sha(p)==m['metadata_sha256']==m['expected_sha256']
with rasterio.open(a.root/cog['image_path']) as ds:
    rgba=ds.read();t=ds.transform
with np.load(D/'canterbury_cogs_r2/out/canterbury_image_owner.npz') as data:owner=data['owner']
assert np.array_equal(rgba[3],(owner>0).astype('uint8')*255) and not np.any(rgba[:3,:, :][:,owner==0])
assert np.count_nonzero(owner)==cog['covered_pixels'] and sha(a.root/cog['image_path'])==cog['image_sha256']
tile_by_id={r['id']:r for r in cog['tiles']}
for i,m in enumerate(cog['metadata'],1):
    r=tile_by_id.get(m['id']);selected=owner==i
    if r is None:assert not selected.any();continue
    assert r['status']=='READ' and selected.sum()==r['contributed_pixels']
    rows,cols=np.where(selected);xs=t.c+(cols+.5)*25;ys=t.f-(rows+.5)*25
    west,south,east,north=m['inferred_bbox'];assert np.all((xs>west)&(xs<east)&(ys>south)&(ys<north))
with rasterio.open(D/'roles_r2/out/canterbury_linz_2024_raw.png') as ds:assert np.array_equal(rgba,ds.read())
for im in roles['imagery']:
    p=a.root/im['path'];assert sha(p)==im['sha256']
    with rasterio.open(p) as ds:n=int((ds.read(4)==255).sum())
    assert n==im['opaque_pixels']
result.update(passed=True,canterbury_metadata_verified=len(cog['metadata']),canterbury_raster_tiles_read=len(cog['tiles']),
    canterbury_image_pixels=cog['covered_pixels'],canterbury_native_whole_file_hashes_verified=False,
    corrected_failures=['Missing metadata parent directory in COG pass r1','Broad GNS clastic-sediment label misclassified greywacke in roles r1'],
    no_scientific_admission=True,full_lp_plate_held=True)
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
