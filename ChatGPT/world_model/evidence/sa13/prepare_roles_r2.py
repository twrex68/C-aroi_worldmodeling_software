"""Prepare mapped role evidence and explicit holds, never qualified district cores."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from rasterio.enums import MergeAlg
from rasterio.shutil import copy as raster_copy
from affine import Affine
from pyproj import CRS,Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
D=a.root/'ChatGPT/world_model/evidence/sa13'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
prior=read(a.root/'ChatGPT/world_model/evidence/nq13/retained_r1/out/RETAINED_QUALIFICATION.json')['rows']
report=dict(status='IN_PROGRESS',sources=[],imagery=[],qualified_examples=0,admitted_area_km2=0,new_layouts=0,terrain_attempts=0)
canterbury_roles={1:'mapped_alluvial_fan_candidate',2:'mapped_bedrock_context_not_proven_D02_core',3:'river_terrace_plain_lake_context',4:'glacial_or_ice_hold',5:'mass_movement_hold',6:'mapped_water_hold',7:'other_surface_context'}
western_roles={1:'older_Western_Cascade_volcanic_candidate',2:'High_Cascade_volcanic_context',3:'surficial_deposit_hold',4:'sedimentary_context',6:'mapped_water_hold',7:'unclassified_geological_context'}
def canterbury(p):
    text=' '.join(str(p.get(k) or '') for k in ('map_unit','descriptio','simple_nam')).lower()
    code=str(p.get('unit_code') or '')
    if code=='water':return 6
    if 'landslide' in text or 'rock avalanche' in text or 'mass movement' in text:return 5
    if 'alluvial fan' in text:return 1
    if any(s in text for s in (' till','till ','outwash','moraine','ice deposit','glacier')) or code=='ice':return 4
    if any(s in text for s in ('alluvium','river deposit','lake deposit','dune deposit','beach deposit','swamp')):return 3
    # GNS uses 'clastic sediment' for sandstone/greywacke as well as loose gravel.
    # Lithified main-rock names provide the bedrock context evidence instead.
    if p.get('main_rock') in {'andesite','basalt','breccia','claystone','conglomerate','dacite','dolerite','ignimbrite','limestone','melange','rhyolite','sandstone','siltstone'}:return 2
    return 7
def western(p):
    group=p.get('TERRANE_GR')
    if group=='Water':return 6
    if group in ('Little Butte Volcanics','Late Western Cascade Volcanics'):return 1
    if group in ('Early High Cascade Volcanics','Late High Cascade Volcanics'):return 2
    if group=='Quaternary Surficial Deposits':return 3
    if group in ('Neogene sedimentary rocks','Willamette Group'):return 4
    return 7
mapping=read(D/'mapping_complete_r1/out/REPORT.json');assert mapping['query_complete']
west_pages=[a.root/mapping['reused_page']]+[a.root/r['path'] for r in mapping['pages']]
west_features=[f for p in west_pages for f in read(p)['features']]
assert len({f['properties'][mapping['id_field']] for f in west_features})==mapping['total_ids']==1093
nz=D/'nz_sources_r1/out/canterbury_geology_wfs.json';nz_data=read(nz)
assert nz_data['numberMatched']==nz_data['numberReturned']==len(nz_data['features'])==490
for ident,lat,lon,features,classify,names,paths in (
    ('canterbury_foothills',-43.55,171.65,nz_data['features'],canterbury,canterbury_roles,[nz]),
    ('western_cascades',44.2,-122.2,west_features,western,western_roles,west_pages)):
    row=next(r for r in prior if r['id']==ident);grid=a.root/row['grid'];assert sha(grid)==row['grid_sha256']
    with rasterio.open(grid) as ds:
        z=ds.read(1);valid=(ds.read_masks(1)>0)&np.isfinite(z)&~np.isin(z,[-9999,-32768,-32767])
        support=valid[::2,::2]&valid[1::2,::2]&valid[::2,1::2]&valid[1::2,1::2]
        transform=ds.transform*Affine.scale(2);rr,cc=np.indices(support.shape,dtype=float)
        tx=Transformer.from_crs(ds.crs,CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m'),always_xy=True)
        for dr,dc in ((0,0),(0,1),(1,0),(1,1)):
            xx,yy=tx.transform(transform.c+(cc+dc)*50,transform.f-(rr+dr)*50)
            support&=(abs(xx)<=24999)&(abs(yy)<=24999)
        assert int(support.sum())==row['candidates'][0]['complete_registered_50m_cells_inside_study']
        records=[];shapes=[];lines=[]
        for f in features:
            p=f['properties'];role=classify(p);geo=transform_geom('EPSG:4326',ds.crs,f['geometry'])
            assert geo['type'] in ('Polygon','MultiPolygon')
            shapes.append((geo,role));polygons=geo['coordinates'] if geo['type']=='MultiPolygon' else [geo['coordinates']]
            lines.extend((dict(type='LineString',coordinates=ring),1) for polygon in polygons for ring in polygon)
            records.append(dict(feature_id=f.get('id'),role_code=role,role=names[role],
                source_unit=p.get('unit_code',p.get('MAP_UNIT_L')),source_name=p.get('map_unit',p.get('MAP_UNIT_N')),
                source_group=p.get('TERRANE_GR'),source_main_rock=p.get('main_rock'),source_description=p.get('descriptio',p.get('des')),
                source_map=p.get('qmap_name',p.get('Citation')),source_identity_confidence=p.get('confidence',p.get('IDConf')),
                positional_accuracy_m=None,qualified=False))
        label=rasterize(shapes,out_shape=support.shape,transform=transform,dtype='uint8')
        overlap=rasterize([(g,1) for g,_ in shapes],out_shape=support.shape,transform=transform,dtype='uint16',merge_alg=MergeAlg.add)>1
        edge=rasterize(lines,out_shape=support.shape,transform=transform,all_touched=True,dtype='uint8')>0
        complete=support&~edge&~overlap&(label>0)
        np.savez_compressed(a.out/(ident+'_role_screen.npz'),numeric_study=support,mapped_role=label,
            mapped_boundary_cells=edge&support,mapped_overlap_cells=overlap&support,mapped_interior=complete)
        rec=a.out/(ident+'_role_features.json');rec.write_text(json.dumps(records,indent=2),encoding='utf-8')
        areas=[dict(role_code=k,role=v,centre_cells=int((support&(label==k)).sum()),
            complete_mapped_interior_cells=int((complete&(label==k)).sum()),
            projected_mapped_interior_km2=float((complete&(label==k)).sum())*.0025,eligible_area=False) for k,v in names.items()]
        report['sources'].append(dict(id=ident,source_grid=row['grid'],source_grid_sha256=row['grid_sha256'],source_crs=ds.crs.to_string(),
            transform=list(transform)[:6],shape=list(support.shape),numeric_study_cells=int(support.sum()),
            geology_features=len(features),geology_inputs=[dict(path=p.relative_to(a.root).as_posix(),sha256=sha(p)) for p in paths],
            mapped_boundary_cells=int((edge&support).sum()),overlapping_polygon_cells=int((overlap&support).sum()),
            unmapped_study_cells=int((support&(label==0)).sum()),roles=areas,
            positional_uncertainty_resolved=False,edge_cells_are_discretization_hold_not_accuracy_buffer=True,
            geology_edition_current_not_verified=True,imagery_exclusions_complete=False,qualified=False))
# Preserve raw registered imagery as a lossless PNG for inspection. No styling,
# composited panels, annotations or changes to the source raster are introduced.
cp=D/'canterbury_cogs_r2/out/canterbury_linz_2024.tif'
png=a.out/'canterbury_linz_2024_raw.png';raster_copy(cp,png,driver='PNG')
with rasterio.open(cp) as src,rasterio.open(png) as dst:assert np.array_equal(src.read(),dst.read())
images=[('flat_tops',D/'us_r1/out/flat_tops_naip.png'),('canterbury_ecan',D/'nz_sources_r1/out/canterbury_2024.png'),('canterbury_linz',cp)]
for ident,p in images:
    with rasterio.open(p) as ds:
        arr=ds.read();assert arr.shape[0]==4
        report['imagery'].append(dict(id=ident,path=p.relative_to(a.root).as_posix(),sha256=sha(p),width=ds.width,height=ds.height,
            opaque_pixels=int((arr[3]==255).sum()),total_pixels=ds.width*ds.height,
            overview_pixel_fraction=float((arr[3]==255).mean()),not_eligible_landscape_area=True))
report.update(status='MAPPED_ROLES_PREPARED_NOT_QUALIFIED',flat_tops_role_hold='No local mapped plateau/scarp/glacial boundaries acquired; complete imagery also remains open.',
    qualified_banks=0,source_use_manifest_unchanged=True,full_lp_plate_held=True)
(a.out/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
