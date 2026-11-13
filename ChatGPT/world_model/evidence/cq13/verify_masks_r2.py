"""Independent readback of geometry, taxonomy, provenance and exclusion algebra."""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import transform_geom
from affine import Affine
from pyproj import Transformer
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir()
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
D=a.root/'ChatGPT/world_model/evidence/cq13';P=D/'masks_final_r1/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r=read(P/'REPORT.json');assert sha(P/'REVIEW_MASKS.npz')==r['review_masks_sha256']
assert sha(D/'SCREENING.json')==r['screening_sha256']
with np.load(P/'REVIEW_MASKS.npz') as q:d={k:q[k] for k in q.files}
study=d['study'];assert study.dtype==bool and study.shape==(1040,1040) and study.sum()==997209
t=Affine(*r['transform'])
with rasterio.open(a.root/r['source_path']) as src:
    assert sha(a.root/r['source_path'])==r['source_sha256'];raw=src.read(1)
    assert src.transform*Affine.scale(2)==t
    # Separate quadrant accumulation, checked over the entire retained frame.
    expected=((raw[::2,::2]+raw[::2,1::2])+raw[1::2,::2])+raw[1::2,1::2]
    assert np.allclose(expected/4,d['height_m'],rtol=0,atol=.0005,equal_nan=True)
geop=a.root/'ChatGPT/world_model/evidence/sa13/nz_sources_r1/out/canterbury_geology_wfs.json'
assert sha(geop)==r['geology_sha256'];geo=read(geop)
taxonomy={
 1:'lQf mQf Q1-2f Q1-4f Q1-6f Q1f Q2-1f Q2-4f Q2f Q4-6f Q6f',
 2:'Ee Eev eMk eMk_b eMk-eMn Jt1_cc Jt1_ch Jt1_cs Jt1w Kem Kma Kma_b Kmd_hr Kmi Kmo_gc Kmr lKe_b lKeb lKm_m Muv Pe Pe_b PEe Plk Tt1 Tt1_f Tt1_fs Tt1_k Tt1_ph YTt1 YTtm',
 3:'lQa mQd Q1-2a Q1a Q1a_af Q1d Q1p Q2-1a Q2-3a Q2a Q4a Q6a uQk',
 4:'emQa mQa mQt Q1-2t Q1t Q1t_lg Q2a_ac Q2a_bf Q2a_tc Q2t Q2t_ac Q2t_bf Q2t_tc Q4-6a Q4-6t Q4t Q6ao Q6t',
 5:'Q1ls_ra Q2ls_ra uQl',6:'water',8:'Q1-2s Q1s Q2s uQs'}
bycode={code:k for k,codes in taxonomy.items() for code in codes.split()}
assert len(bycode)==sum(len(v.split()) for v in taxonomy.values())
geoms=[];hard=[]
for f in geo['features']:
    code=f['properties']['unit_code'];v=bycode[code];g=transform_geom(4326,r['crs'],f['geometry'])
    geoms.append((g,v))
    if v in (5,6) or code=='Q1a_af':hard.append((g,1))
def burn(gs,all_touched=False):return rasterize(gs,out_shape=study.shape,transform=t,all_touched=all_touched,fill=0,dtype='uint16')
assert np.array_equal(burn(geoms),d['role'])
assert np.array_equal(burn(hard,True).astype(bool)&study,d['mapped_process_hold'])
manual=read(P/'REVIEW_POLYGONS.json');tx=Transformer.from_crs(2193,r['crs'],always_xy=True);groups={}
for row in manual:
    # Reconstruct from original image-pixel edges using a separate coordinate API.
    xy=[tx.transform(1465550+25*x,5202625-25*y) for x,y in row['pixels']]
    m=burn([(dict(type='Polygon',coordinates=[xy]),1)],True).astype(bool)&study
    assert int(m.sum())==row['touched_study_cells']
    groups.setdefault(row['category'],np.zeros(study.shape,bool));groups[row['category']]|=m
assert np.array_equal(groups['visible_works_hold'],d['visible_works_hold'])
assert np.array_equal(groups['occluded_review_hold'],d['occluded_review_hold'])
union=np.zeros(study.shape,bool)
for k in ('mapped_process_hold','visible_works_hold','occluded_review_hold','mapped_edge','unresolved_parent_hold'):
    assert not d[k][~study].any();union|=d[k]
assert np.array_equal(union,d['screened_hold_union'])
assert not d['qualified_measurement_support'].any()
assert np.array_equal(d['d11_candidate_after_known_holds'],study&(d['role']==1)&~union)
assert np.array_equal(d['bedrock_candidate_after_known_holds'],study&(d['role']==2)&~union)
items=read(D/'masks_prepare_r2/out/SURVEY_ITEMS.json');assert len(items)==571
assert all(sha((a.root/v['path']))==v['sha256'] for v in items)
counts=np.zeros(study.shape,np.uint16);flags=np.zeros_like(counts)
for si,s in enumerate(r['surveys']):
    gs=[(transform_geom(4326,r['crs'],read((a.root/x['path']))['geometry']),1) for x in items if x['survey']==s['survey']]
    m=burn(gs,True).astype(bool)&study
    assert int(m.sum())==s['touched_cells'];counts+=m;flags[m]|=1<<si
assert np.array_equal(counts,d['survey_count']) and np.array_equal(flags,d['survey_flags'])
assert counts[study].min()>0 and r['missing_parent_tiles']==['BY22']
assert len(r['missing_item_urls'])==13 and d['unresolved_parent_hold'].sum()==187
assert sha(a.root/r['image_path'])==r['image_sha256'] and d['complete_overview'][study].all()
for x in r['roles']:
    m=study&(d['role']==x['code']);n=int((m&d['mapped_interior']).sum())
    assert n==x['mapped_interior_cells'] and n/400==x['mapped_interior_km2']
    assert int((m&~union).sum())==x['remaining_after_known_holds_cells']
assert not r['role_boundary_uncertainty_resolved'] and not r['imagery_screening_complete']
assert r['qualified_examples']==r['qualified_banks']==r['admitted_area_km2']==0
result=dict(passed=True,study_cells=int(study.sum()),checked_height_cells=raw.size,
    verified_survey_items=571,unresolved_items=13,unresolved_parent_hold_cells=187,
    taxonomy_units=len(bycode),geology_features=len(geo['features']),all_saved_mask_cells_checked=True,
    manual_hold_registration_verified=True,potential_survey_footprints_verified=True,
    source_priority_not_inferred=True,qualified_examples=0,qualified_banks=0,admitted_area_km2=0,
    candidate_after_partial_screen_km2=int((study&~union).sum())/400,review_mask_sha256=sha(P/'REVIEW_MASKS.npz'))
(a.out/'VERIFY.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

