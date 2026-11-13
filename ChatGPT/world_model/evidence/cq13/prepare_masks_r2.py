import sys, traceback
from pathlib import Path
_out = Path(sys.argv[sys.argv.index('--out')+1])
def _fail(k,v,t):
    _out.mkdir(parents=True,exist_ok=True)
    (_out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
sys.excepthook=_fail
"""Frozen-source Canterbury qualification masks, with unresolved support explicit."""
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom, reproject, Resampling
from affine import Affine


from pyproj import Transformer
from rasterio.windows import Window

ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
R=a.root;D=R/'ChatGPT/world_model/evidence/cq13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
old=read(R/'ChatGPT/world_model/evidence/sa13/roles_r2/out/REPORT.json')['sources'][0]
grid=R/old['source_grid'];assert sha(grid)==old['source_grid_sha256']
t=Affine(*old['transform']);sz=tuple(old['shape']);crs=old['source_crs']
with np.load(R/'ChatGPT/world_model/evidence/sa13/roles_r2/out/canterbury_foothills_role_screen.npz') as q:
    study=q['numeric_study'];old_role=q['mapped_role'];old_edge=q['mapped_boundary_cells']
with rasterio.open(grid) as ds:
    raw=ds.read(1);z=raw.reshape(sz[0],2,sz[1],2).mean((1,3))
assert study.sum()==997209
def burn(geoms,all_touched=False):
    return rasterize(geoms,out_shape=sz,transform=t,fill=0,all_touched=all_touched,dtype='uint16') if geoms else np.zeros(sz,np.uint16)
def project(g,src=4326):return transform_geom(src,crs,g)
geo_path=R/'ChatGPT/world_model/evidence/sa13/nz_sources_r1/out/canterbury_geology_wfs.json'
geo=read(geo_path);labels=[];features=[];edges=[]
names={1:'mapped_fan_candidate',2:'bedrock_context_not_D02_core',3:'alluvial_terrace_plain_lake_context',4:'glacial_deposit_or_outwash_context',5:'mass_movement_hold',6:'mapped_water_hold',7:'other_context',8:'slope_scree_colluvium_context',9:'mapped_ice_hold'}
rocks={'andesite','basalt','breccia','claystone','conglomerate','dacite','dolerite','ignimbrite','limestone','melange','rhyolite','sandstone','siltstone'}
def role(p):
    unit=(p.get('map_unit') or '').lower();code=p.get('unit_code');desc=(p.get('descriptio') or '').lower()
    if code=='water':return 6
    if code=='ice':return 9
    if 'landslide' in unit or 'rock avalanche' in unit:return 5
    # Interpret the named mapped unit, never an incidental neighboring process.
    if 'alluvial fan' in unit:return 1
    if 'slope deposit' in unit:return 8
    if any(s in unit for s in ('till','outwash','moraine','glacier')):return 4
    if any(s in unit for s in ('alluvium','alluvial','river','lake','dune','swamp','beach')):return 3
    if p.get('main_rock') in rocks:return 2
    return 7
for f in geo['features']:
    p=f['properties'];code=role(p);g=project(f['geometry'])
    labels.append((g,code));edges.extend((dict(type='LineString',coordinates=ring),1) for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]) for ring in poly)
    features.append(dict(id=f['id'],unit_code=p.get('unit_code'),map_unit=p.get('map_unit'),description=p.get('descriptio'),role_code=code,role=names[code]))
lab=burn(labels);edge=burn(edges,True).astype(bool)&study
assert np.array_equal(edge,old_edge)
interior=study&~edge
save(a.out/'ROLE_FEATURES.json',features)
survey=read(D/'survey_r2/out/REPORT.json');verified=[r for r in survey['items'] if r['status']=='VERIFIED']
assert len(verified)==571 and not survey['identity_mismatches']
rb_path=R/survey['source_path'];rb=read(rb_path);assert sha(rb_path)==survey['source_sha256']
expected={}
for parent in rb['source_files']:
    for x in parent['source_stac_links']:
        if x['rel']=='derived_from':expected.setdefault(x['href'].replace('s3://nz-elevation','https://nz-elevation.s3.ap-southeast-2.amazonaws.com'),[]).append(parent['stac_id'])
missing=sorted(set(expected)-{r['url'] for r in verified});assert len(missing)==13
unresolved_parents=sorted({p for u in missing for p in expected[u]})
parent_hold=[]
for p in rb['source_files']:
    if p['stac_id'] not in unresolved_parents:continue
    tr=Affine(*p['native_transform'][:6]);h,w=p['native_shape']
    parent_hold.append((project(dict(type='Polygon',coordinates=[[[tr.c,tr.f],[tr.c+w,tr.f],[tr.c+w,tr.f-h],[tr.c,tr.f-h],[tr.c,tr.f]]]),2193),1))
unresolved=burn(parent_hold,True).astype(bool)&study
surveys=sorted({r['survey'] for r in verified});counts=np.zeros(sz,np.uint16);flags=np.zeros(sz,np.uint16);survey_rows=[];item_rows=[]
for si,s in enumerate(surveys):
    gs=[];items=[r for r in verified if r['survey']==s]
    for r in items:
        p=R/r['path'];assert sha(p)==r['expected_sha256']==r['sha256'];obj=read(p)
        assert obj['geometry']==r['geometry']
        g=project(r['geometry']);m=burn([(g,1)],True).astype(bool)&study
        item_rows.append(dict(url=r['url'],path=r['path'],sha256=r['sha256'],survey=s,id=r['id'],study_touched_cells=int(m.sum()),start_datetime=r['properties'].get('start_datetime'),end_datetime=r['properties'].get('end_datetime')))
        if m.any():gs.append((g,1))
    m=burn(gs,True).astype(bool)&study
    counts+=m;flags[m]|=1<<si
    touching=[r for r in item_rows if r['survey']==s and r['study_touched_cells']]
    survey_rows.append(dict(survey=s,verified_items=len(items),study_intersecting_items=len(touching),touched_cells=int(m.sum()),projected_touched_km2=int(m.sum())/400,start_datetime=min((r['start_datetime'] for r in touching if r['start_datetime']),default=None),end_datetime=max((r['end_datetime'] for r in touching if r['end_datetime']),default=None)))
save(a.out/'SURVEY_ITEMS.json',item_rows)
# Mapped line accuracy remains categorical. Do not turn map scale into a buffer.
lines={};line_report={}
for name in ('faults','folds','boundaries'):
    p=D/f'context_r1/out/{name}/response.bin';j=read(p);assert j['totalFeatures']==len(j['features'])
    rows=[];gs=[]
    for f in j['features']:
        props=f['properties'];g=project(f['geometry']);hit=burn([(g,1)],True).astype(bool)&study
        if not hit.any():continue
        rows.append(dict(id=f['id'],properties=props,touched_study_cells=int(hit.sum())))
        if name!='faults' or props.get('dom_sense') in ('reverse','thrust'):gs.append((g,1))
    lines[name]=burn(gs,True).astype(bool)&study
    line_report[name]=dict(query_features=len(j['features']),study_features=len(rows),accuracy_categories=dict(Counter(r['properties']['accuracy'] for r in rows)),features=rows,sha256=sha(p))
save(a.out/'STRUCTURES.json',line_report)
# Warp the already-verified overview for registration and display, not new detail.
img_path=R/'ChatGPT/world_model/evidence/ci13/imagery_r1/out/canterbury_linz_2024.tif'
with rasterio.open(img_path) as ds:
    image=ds.read();im_t=ds.transform;im_crs=ds.crs
    rgba=np.zeros((4,*sz),np.uint8)
    for k in range(4):reproject(image[k],rgba[k],src_transform=im_t,src_crs=im_crs,dst_transform=t,dst_crs=crs,resampling=Resampling.nearest,num_threads=1)
assert (rgba[3,study]==255).all()
with np.load(R/'ChatGPT/world_model/evidence/ci13/verify_r1/out/canterbury_50m_overview_support.npz') as q:coverage=q['complete_overview_support']
assert coverage[study].all()
# Review polygons are specified separately after inspecting the raw pixels.
# No RGB threshold is asserted to detect canopy, snow, water or engineered ground.
np.savez_compressed(a.out/'PREPARED.npz',height_m=z,study=study,role=lab,mapped_edge=edge,mapped_interior=interior,
    survey_count=counts,survey_flags=flags,unresolved_parent_hold=unresolved,overview_rgba=rgba,
    reverse_thrust_lines=lines['faults'],fold_lines=lines['folds'],geology_lines=lines['boundaries'],complete_overview=coverage)
for i,(x,y) in enumerate(((0,0),(1016,0),(0,1016),(1016,1016))):
    crop=image[:,y:min(y+1017,2033),x:min(x+1016,2032)]
    with rasterio.open(a.out/f'raw_quadrant_{i}.png','w',driver='PNG',width=crop.shape[2],height=crop.shape[1],count=4,dtype='uint8') as dst:dst.write(crop)
report=dict(status='PREPARED_NOT_QUALIFIED',shape=list(sz),transform=list(t)[:6],crs=crs,source_path=grid.relative_to(R).as_posix(),source_sha256=sha(grid),image_path=img_path.relative_to(R).as_posix(),image_sha256=sha(img_path),geology_sha256=sha(geo_path),study_cells=int(study.sum()),projected_study_km2=int(study.sum())/400,
    roles=[dict(code=k,name=v,centre_cells=int((study&(lab==k)).sum()),mapped_interior_cells=int((interior&(lab==k)).sum()),mapped_interior_km2=int((interior&(lab==k)).sum())/400,eligible=False) for k,v in names.items()],
    changed_from_prior_role_cells=int((study&(lab!=old_role)).sum()),prior_fan_now_slope_cells=int((study&(old_role==1)&(lab==8)).sum()),
    missing_item_urls=missing,missing_parent_tiles=unresolved_parents,unresolved_parent_touched_cells=int(unresolved.sum()),
    metadata_verified=571,metadata_unresolved=13,metadata_mismatches=0,surveys=survey_rows,
    no_verified_footprint_cells=int((study&(counts==0)).sum()),one_survey_footprint_cells=int((study&(counts==1)).sum()),multiple_survey_footprint_cells=int((study&(counts>1)).sum()),
    survey_footprints_are_potential_not_pixel_priority=True,footprint_cells_use_all_touched=True,
    role_boundary_accuracy_metres=None,role_boundary_uncertainty_resolved=False,
    native_whole_file_checksums_verified=False,qualified_examples=0,admitted_area_km2=0)
save(a.out/'REPORT.json',report)
print(json.dumps({k:v for k,v in report.items() if k not in ('missing_item_urls','surveys','roles')},indent=2))

