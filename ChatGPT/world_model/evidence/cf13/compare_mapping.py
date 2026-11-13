"""Bounded Canterbury map comparison; no qualified core or production changes.

Reuse check: cq13/prepare_masks_r2.py supplies the unchanged grid and boundary
burn pattern; sa13 complete mapping supplies exact-ID completeness. This is
throwaway source analysis, not a second descriptor framework. Inputs are frozen
cf13 responses and cq13 masks. Outputs retain explicit map disagreements/holds.
"""
import argparse, hashlib, json, sys, traceback
from collections import Counter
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
R=a.root;D=R/'ChatGPT/world_model/evidence/cf13';P=R/'ChatGPT/world_model/evidence/cq13/masks_final_r1/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
old=read(P/'REPORT_v2.json');t=Affine(*old['transform']);sz=tuple(old['shape']);crs=old['crs']
with np.load(P/'REVIEW_MASKS.npz') as q:prev={k:q[k] for k in q.files}
study=prev['study'];assert study.sum()==997209
pages=[];groups={};inputs=[]
for job in ('geometry_r1','geometry_recovery_r1','geometry_recovery_r2'):
    rp=D/job/'out/REPORT.json';inputs.append(dict(path=rp.relative_to(R).as_posix(),sha256=sha(rp)))
    for row in read(rp)['responses']:
        if row['status']!='RETAINED':continue
        p=R/row['path'];assert sha(p)==row['sha256'];obj=read(p)
        assert not obj.get('exceededTransferLimit',False)
        ids=[f['properties'][row['id_field']] for f in obj['features']]
        assert len(ids)==len(set(ids)) and set(ids)==set(row['expected_ids'])
        src=row['source_id'];groups.setdefault(src,[])
        for f in obj['features']:
            assert f['geometry'] is not None
            declared=obj.get('crs',{}).get('properties',{}).get('name','EPSG:4326')
            g=transform_geom(declared,crs,f['geometry'])
            groups[src].append((f['properties'],g,row.get('geometry_generalization_m',0)))
        pages.append(dict(path=row['path'],sha256=row['sha256'],source_id=src,features=len(ids),id_field=row['id_field'],geometry_crs=declared,generalization_m=row.get('geometry_generalization_m',0)))
complete={}
for name,fs in groups.items():
    ip=D/'ids_r1/out'/name/'response.bin';j=read(ip);field=j['objectIdFieldName'];ids=[x[0][field] for x in fs]
    assert len(ids)==len(set(ids)) and set(ids)==set(j['objectIds'])
    complete[name]=dict(features=len(ids),id_query_sha256=sha(ip),exact_id_set=True)
def burn(gs,touch=False):
    return rasterize(gs,out_shape=sz,transform=t,all_touched=touch,fill=0,dtype='uint32') if gs else np.zeros(sz,np.uint32)
def edges(g):
    assert g['type'] in ('Polygon','MultiPolygon'),g['type']
    return [(dict(type='LineString',coordinates=r),1) for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]) for r in poly]
meta=read(D/'metadata_r1/out/geomorphology_layers/response.bin')
legend={x['value']:x['label'] for l in meta['layers'] if l['id']==3 for x in l['drawingInfo']['renderer']['uniqueValueInfos']}
units=groups['geomorph_units'];codes=sorted({p['UNIT_CODE'] for p,g,d in units});lookup={c:i+1 for i,c in enumerate(codes)}
unit=burn([(g,lookup[p['UNIT_CODE']]) for p,g,d in units]);unit_id=burn([(g,p['OBJECTID']) for p,g,d in units])
unit_edge=burn([e for p,g,d in units for e in edges(g)],True).astype(bool)&study
def units_where(test):return np.isin(unit,[lookup[c] for c in codes if test(c,legend.get(c,''))])&study
fan=units_where(lambda c,l:'alluvial fan' in l.lower())
bedrock=units_where(lambda c,l:c=='B')
ice_bedrock=units_where(lambda c,l:c in ('B_is','B_ist'))
process=units_where(lambda c,l:c in ('water','river','glacier','hum','landslide','swamp','ket'))
glacial=units_where(lambda c,l:any(s in l.lower() for s in ('moraine','outwash','ice-','rock glacier')))
lc=groups['landcover'];lc_names={int(p['Class_2023']):p['Name_2023'] for p,g,d in lc}
lc_class=burn([(g,int(p['Class_2023'])) for p,g,d in lc])
lc_edge=burn([e for p,g,d in lc for e in edges(g)],True).astype(bool)&study
generalized_hold=burn([(g,1) for p,g,d in lc if d],True).astype(bool)&study
works_codes=[c for c,n in lc_names.items() if any(s in n.lower() for s in ('built-up','transport','mine','dump','urban park'))]
cover_codes=[c for c,n in lc_names.items() if any(s in n.lower() for s in ('forest','woodland','snow','ice','lake','pond','river','mangrove'))]
works=study&np.isin(lc_class,works_codes);cover=study&np.isin(lc_class,cover_codes)
# Hold every mapped carriageway-touched cell and its 8 neighboring cells.
# This grid guard includes recorded widths up to 100 m, not unrecorded earthworks
# or a claimed bound on source geolocation error. Those uncertainties stay open.
roads=groups['roads'];widths=[float(p['cway_width'] or 0) for p,g,d in roads]
assert all(0<=w<=100 for w in widths)
road_line=burn([(g,1) for p,g,d in roads],True).astype(bool)
pad=np.pad(road_line,1);road_guard=np.zeros(sz,bool)
for dy in range(3):
    for dx in range(3):road_guard|=pad[dy:dy+sz[0],dx:dx+sz[1]]
road_guard&=study
old_fan=(prev['role']==1)&prev['mapped_interior']
agreement=old_fan&fan&~unit_edge
disagreement=study&(old_fan^fan)
new_hold=study&(prev['screened_hold_union']|unit_edge|lc_edge|generalized_hold|works|cover|road_guard|process|(unit==0)|(lc_class==0))
dual_candidate=agreement&~new_hold
bedrock_candidate=prev['bedrock_candidate_after_known_holds']&bedrock&~new_hold
out=dict(study=study,unit_code=unit,unit_id=unit_id,geomorph_edge=unit_edge,geomorph_fan=fan,geomorph_bedrock=bedrock,
 ice_modified_bedrock=ice_bedrock,geomorph_process_hold=process,glacial_context=glacial,landcover_class=lc_class,
 landcover_edge=lc_edge,generalized_geometry_hold=generalized_hold,landcover_works=works,landcover_cover_hold=cover,
 road_line=road_line&study,road_grid_guard=road_guard,fan_agreement=agreement,fan_disagreement=disagreement,
 conservative_hold_union=new_hold,dual_fan_candidate=dual_candidate,bedrock_candidate=bedrock_candidate,
 qualified_measurement_support=np.zeros(sz,bool))
np.savez_compressed(a.out/'MAPPING_CHECKS.npz',**out)
area=lambda m:round(int(np.count_nonzero(m))/400,7)
fans=[]
for p,g,d in units:
    if 'alluvial fan' not in legend.get(p['UNIT_CODE'],'').lower():continue
    m=study&(unit_id==p['OBJECTID']);hit=m&dual_candidate
    if not m.any():continue
    ys,xs=np.where(m);ys1,xs1=np.where(hit)
    fans.append(dict(objectid=p['OBJECTID'],unit=p['UNIT_CODE'],feature=p['FEATURE'],source=p['SOURCE'],mapped_km2=area(m),dual_candidate_km2=area(hit),
        grid_bbox=[int(xs.min()),int(ys.min()),int(xs.max()+1),int(ys.max()+1)],
        candidate_pixel=None if not hit.any() else [int(xs1[len(xs1)//2]),int(ys1[len(ys1)//2])],qualified=False))
save(a.out/'FAN_TARGETS.json',sorted(fans,key=lambda r:r['dual_candidate_km2'],reverse=True))
report=dict(status='MAP_COMPARISON_COMPLETE_QUALIFICATION_HELD',qualified_examples=0,qualified_banks=0,admitted_area_km2=0,
 study_cells=int(study.sum()),study_km2=area(study),shape=sz,transform=list(t)[:6],crs=crs,source_counts=complete,
 previous_masks_path=(P/'REVIEW_MASKS.npz').relative_to(R).as_posix(),previous_masks_sha256=sha(P/'REVIEW_MASKS.npz'),
 source_path=old['source_path'],source_sha256=sha(R/old['source_path']),image_path=old['image_path'],image_sha256=sha(R/old['image_path']),
 mapping_masks_sha256=sha(a.out/'MAPPING_CHECKS.npz'),inputs=inputs,pages=pages,
 areas_km2={k:area(v) for k,v in out.items() if v.dtype==bool},
 units=[dict(index=lookup[c],code=c,label=legend.get(c,'UNRESOLVED'),study_km2=area(study&(unit==lookup[c]))) for c in codes],
 landcover=[dict(code=c,name=n,study_km2=area(study&(lc_class==c)),works_hold=c in works_codes,cover_hold=c in cover_codes) for c,n in sorted(lc_names.items())],
 boundary_accuracy=dict(Counter(p['ACCURACY'] for p,g,d in groups['geomorph_boundaries'])),
 road_width_min_m=min(widths),road_width_max_m=max(widths),road_unknown_width_count=widths.count(0),
 limitations=['GNS map agreement is not independent provider confirmation or quantified local accuracy.',
 'Entire returned 5 m generalized LCDB polygons are held; retained original-page size failures are not concealed.',
 'LCDB is generalized 2023/24 cover, not a complete works inventory; Ashburton RAMM omits other jurisdictions/private works.',
 'Grid edge/road guards do not establish source-position uncertainty; no borrowed map-scale error radius.',
 'D11 apex, toe and coalesced sectors and D02 structural ridge/valley core remain to be independently delineated.',
 'All candidates remain unqualified; saved terrain, old masks and production manifest are unchanged.'])
assert report['source_sha256']==old['source_sha256'] and report['image_sha256']==old['image_sha256']
save(a.out/'REPORT.json',report)
print(json.dumps(dict(areas_km2=report['areas_km2'],source_counts=complete),indent=2))
