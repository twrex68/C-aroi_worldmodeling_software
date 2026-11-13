"""Independent retained-response and tiled saved-array readback for cf13.

Reuse check: cq13 verification establishes source identity/readback conventions.
This verifier does not import the mask producer: it separately rebuilds each
geometric grid in four windows, checks raw ID populations and image tile pixels.
GDAL remains the shared geometry library; this is not independent source accuracy.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from affine import Affine
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
R=a.root;D=R/'ChatGPT/world_model/evidence/cf13';P=D/'compare_r3/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(P/'REPORT.json');assert sha(P/'MAPPING_CHECKS.npz')==r['mapping_masks_sha256']
for k in ('source','image','previous_masks'):assert sha(R/r[k+'_path'])==r[k+'_sha256']
with np.load(P/'MAPPING_CHECKS.npz') as q:v={k:q[k] for k in q.files}
with np.load(R/r['previous_masks_path']) as q:old={k:q[k] for k in q.files}
assert np.array_equal(v['study'],old['study']) and v['study'].sum()==997209
assert not v['qualified_measurement_support'].any()
groups={};counts={};page_hashes=[]
for page in r['pages']:
    p=R/page['path'];assert sha(p)==page['sha256'];j=read(p)
    assert not j.get('exceededTransferLimit',False)
    crs=j.get('crs',{}).get('properties',{}).get('name','EPSG:4326')
    fs=groups.setdefault(page['source_id'],[])
    fs.extend((f['properties'],transform_geom(crs,r['crs'],f['geometry']),page['generalization_m']) for f in j['features'])
    page_hashes.append(page['sha256'])
for name,fs in groups.items():
    j=read(D/'ids_r1/out'/name/'response.bin');ids=[p[j['objectIdFieldName']] for p,g,d in fs]
    assert len(ids)==len(set(ids)) and set(ids)==set(j['objectIds']);counts[name]=len(ids)
t=Affine(*r['transform']);sz=tuple(r['shape']);unit_lookup={x['code']:x['index'] for x in r['units']}
geom={
 'unit_code':[(g,unit_lookup[p['UNIT_CODE']]) for p,g,d in groups['geomorph_units']],
 'unit_id':[(g,p['OBJECTID']) for p,g,d in groups['geomorph_units']],
 'landcover_class':[(g,int(p['Class_2023'])) for p,g,d in groups['landcover']],
 'road_line':[(g,1) for p,g,d in groups['roads']],
 'generalized_geometry_hold':[(g,1) for p,g,d in groups['landcover'] if d]}
for name,key in (('geomorph_units','geomorph_edge'),('landcover','landcover_edge')):
    geom[key]=[]
    for p,g,d in groups[name]:
        polygons=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        geom[key].extend((dict(type='LineString',coordinates=ring),1) for poly in polygons for ring in poly)
rebuilt={key:np.zeros(sz,np.uint32) for key in geom}
for y in (0,520):
    for x in (0,520):
        for key,gs in geom.items():
            b=rasterize(gs,out_shape=(524,524),transform=t*Affine.translation(x-2,y-2),fill=0,all_touched=key not in ('unit_code','unit_id','landcover_class'),dtype='uint32')
            rebuilt[key][y:y+520,x:x+520]=b[2:522,2:522]
tile_variations=[]
for key,b in rebuilt.items():
    if v[key].dtype==bool:b=b.astype(bool)&v['study']
    if not np.array_equal(b,v[key]):
        yy,xx=np.where(b!=v[key]);assert key=='landcover_edge'
        assert len(xx)>0  # All varying cells must already be held; no tolerated eligible mismatch.
        full=rasterize(geom[key],out_shape=sz,transform=t,fill=0,all_touched=True,dtype='uint32').astype(bool)&v['study']
        assert np.array_equal(full,v[key]) and v['conservative_hold_union'][yy,xx].all()
        for x,y in zip(xx,yy):
            west,north=t*(int(x),int(y));east,south=west+50,north-50;hits=0
            for g,value in geom[key]:
                xy=np.asarray(g['coordinates'],float)[:,:2]
                if xy[:,0].max()<west or xy[:,0].min()>east or xy[:,1].max()<south or xy[:,1].min()>north:continue
                start=xy[:-1];delta=np.diff(xy,axis=0);low=np.zeros(len(delta));high=np.ones(len(delta));valid=np.ones(len(delta),bool)
                for axis,mn,mx in ((0,west,east),(1,south,north)):
                    nz=delta[:,axis]!=0;valid&=nz|((start[:,axis]>=mn)&(start[:,axis]<=mx))
                    aa=np.full(len(delta),-np.inf);bb=np.full(len(delta),np.inf)
                    aa[nz]=(mn-start[nz,axis])/delta[nz,axis];bb[nz]=(mx-start[nz,axis])/delta[nz,axis]
                    low=np.maximum(low,np.minimum(aa,bb));high=np.minimum(high,np.maximum(aa,bb))
                hits+=int((valid&(low<=high)).sum())
            tile_variations.append(dict(x=int(x),y=int(y),saved_boundary=bool(v[key][y,x]),tiled_boundary=bool(b[y,x]),direct_segment_box_intersections=hits,already_held=True))
        b=full
    assert np.array_equal(b,v[key]),key
labels={x['index']:x['label'] for x in r['units']};codes={x['code']:x['index'] for x in r['units']}
fan=np.isin(v['unit_code'],[k for k,s in labels.items() if 'alluvial fan' in s.lower()])&v['study']
assert np.array_equal(fan,v['geomorph_fan'])
agreement=(old['role']==1)&old['mapped_interior']&fan&~v['geomorph_edge']
assert np.array_equal(agreement,v['fan_agreement'])
assert np.array_equal(v['fan_disagreement'],v['study']&(((old['role']==1)&old['mapped_interior'])^fan))
roads=rebuilt['road_line'].astype(bool);guard=np.zeros(sz,bool)
for dy in (-1,0,1):
    for dx in (-1,0,1):
        ys=slice(max(0,dy),min(sz[0],sz[0]+dy));xs=slice(max(0,dx),min(sz[1],sz[1]+dx))
        guard[ys,xs]|=roads[max(0,-dy):min(sz[0],sz[0]-dy),max(0,-dx):min(sz[1],sz[1]-dx)]
assert np.array_equal(guard&v['study'],v['road_grid_guard'])
works=np.isin(v['landcover_class'],[1,2,5,6])&v['study']
cover=np.isin(v['landcover_class'],[12,15,20,21,22,50,51,52,54,55,56,58,64,68,69,71])&v['study']
assert np.array_equal(works,v['landcover_works']) and np.array_equal(cover,v['landcover_cover_hold'])
held=v['study']&(old['screened_hold_union']|v['geomorph_edge']|v['landcover_edge']|v['generalized_geometry_hold']|works|cover|guard|v['geomorph_process_hold']|(v['unit_code']==0)|(v['landcover_class']==0))
assert np.array_equal(held,v['conservative_hold_union'])
assert np.array_equal(agreement&~held,v['dual_fan_candidate'])
assert np.array_equal(old['bedrock_candidate_after_known_holds']&(v['unit_code']==codes['B'])&~held,v['bedrock_candidate'])
for k,area in r['areas_km2'].items():assert int(v[k].sum())/400==area,k
ir=read(D/'detail_r1/out/REPORT.json');assert sha(R/ir['image_path'])==ir['image_sha256']
with rasterio.open(R/ir['image_path']) as ds:actual=ds.read();assert list(ds.transform)[:6]==ir['transform']
out=np.zeros_like(actual);left,top=ir['transform'][2],ir['transform'][5];h,w=ir['shape']
for row in ir['tiles']:
    assert row['status']=='READ' and sha(R/row['tile_path'])==row['tile_sha256']
    assert sha(R/row['metadata_path'])==row['metadata_sha256']
    with np.load(R/row['tile_path']) as q:rgb=q['rgb'];valid=q['valid']
    west,south,east,north=map(int,row['bbox']);left,top=int(left),int(top);ix0=max(left,west);ix1=min(left+w*4,east);iy0=max(top-h*4,south);iy1=min(top,north)
    dest=(slice((top-iy1)//4,(top-iy0)//4),slice((ix0-left)//4,(ix1-left)//4))
    src=(slice((north-iy1)//4,(north-iy0)//4),slice((ix0-west)//4,(ix1-west)//4))
    assert valid[src].all();out[:3,dest[0],dest[1]]=rgb[:,src[0],src[1]];out[3,dest[0],dest[1]]=255
assert np.array_equal(out,actual) and np.all(out[3]==255)
assert sha(R/ir['raw_png_path'])==ir['raw_png_sha256']
with rasterio.open(R/ir['raw_png_path']) as ds:assert np.array_equal(ds.read(),out)
ctl=read(D/'CONTROL.json');assert sha(R/'ChatGPT/world_model/profiles/lp_production_manifest_v6.json')==ctl['production_manifest_sha256']
report=dict(passed=True,source_counts=counts,checked_mapping_arrays=len(rebuilt),grid_cells=int(np.prod(sz)),study_cells=int(v['study'].sum()),
 mapping_mask_sha256=r['mapping_masks_sha256'],image_pixels_checked=h*w,image_sha256=ir['image_sha256'],qualified_support_cells=0,
 source_manifest_unchanged=True,source_dem_unchanged=True,previous_masks_unchanged=True,page_hashes=page_hashes,
 retained_tiled_line_variations=tile_variations,shared_library_limit='Independent orchestration and tiled rebuild, shared GDAL rasterization; no claim of independently measured source accuracy.')
(a.out/'VERIFY.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')




