"""Finalize review masks with scientific holds; never promote candidates to cores."""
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
D=a.root/'ChatGPT/world_model/evidence/cq13';P=D/'masks_prepare_r2/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
report=read(P/'REPORT.json');t=Affine(*report['transform']);sz=tuple(report['shape'])
with np.load(P/'PREPARED.npz') as q:data={k:q[k] for k in q.files}
study=data['study'];lab=data['role'].copy();records=read(P/'ROLE_FEATURES.json')
geology=read(a.root/'ChatGPT/world_model/evidence/sa13/nz_sources_r1/out/canterbury_geology_wfs.json')
rocks={'andesite','basalt','breccia','claystone','conglomerate','dacite','dolerite','ignimbrite','limestone','melange','rhyolite','sandstone','siltstone'}
def burn(gs):return rasterize(gs,out_shape=sz,transform=t,fill=0,all_touched=True,dtype='uint8').astype(bool)&study if gs else np.zeros(sz,bool)
corrections=[];hard=[]
for f,r in zip(geology['features'],records):
    assert f['id']==r['id'];p=f['properties'];g=transform_geom(4326,report['crs'],f['geometry'])
    # Proper names such as Broken River Formation must not become river sediment.
    if r['role_code']==3 and p.get('main_rock') in rocks:
        corrections.append((g,2));r.update(role_code=2,role='bedrock_context_not_D02_core')
    if r['role_code'] in (5,6,9) or p.get('unit_code')=='Q1a_af':hard.append((g,1))
if corrections:
    fix=rasterize(corrections,out_shape=sz,transform=t,fill=0,dtype='uint8');lab[fix>0]=fix[fix>0]
assert next(r for r in records if r['unit_code']=='lKeb')['role_code']==2
assert next(r for r in records if r['unit_code']=='Kmd_hr')['role_code']==2
assert all(r['role_code']==8 for r in records if 'slope deposit' in (r['map_unit'] or '').lower())
assert all(r['role_code']==1 for r in records if 'alluvial fan' in (r['map_unit'] or '').lower())
spec=read(D/'SCREENING.json');manual=[];review_masks={}
for p in spec['polygons']:
    coords=[(1465550+x*25,5202625-y*25) for x,y in p['pixels']]
    g=transform_geom(2193,report['crs'],dict(type='Polygon',coordinates=[coords]))
    mask=burn([(g,1)]);review_masks[p['id']]=mask
    manual.append(dict(**p,geometry=dict(type='Polygon',coordinates=[coords]),crs='EPSG:2193',touched_study_cells=int(mask.sum()),projected_hold_km2=int(mask.sum())/400))
process=burn(hard);works=review_masks['settlement_review_hold'];occluded=np.logical_or.reduce([m for k,m in review_masks.items() if k!='settlement_review_hold'])
boundary=data['mapped_edge'];source=data['unresolved_parent_hold']
union=process|works|occluded|boundary|source
data.update(role=lab,mapped_process_hold=process,visible_works_hold=works,occluded_review_hold=occluded,screened_hold_union=union,
    d11_candidate_after_known_holds=study&(lab==1)&~union,
    bedrock_candidate_after_known_holds=study&(lab==2)&~union,
    qualified_measurement_support=np.zeros(sz,bool))
np.savez_compressed(a.out/'REVIEW_MASKS.npz',**data)
save(a.out/'ROLE_FEATURES.json',records);save(a.out/'REVIEW_POLYGONS.json',manual)
for r in report['roles']:
    m=study&(lab==r['code']);n=int((m&data['mapped_interior']).sum())
    r.update(centre_cells=int(m.sum()),mapped_interior_cells=n,mapped_interior_km2=n/400,
        remaining_after_known_holds_cells=int((m&~union).sum()),remaining_after_known_holds_km2=int((m&~union).sum())/400)
report.update(status='REVIEWABLE_PARTIAL_QUALIFICATION_NO_ADMISSION',prepared_input_sha256=sha(P/'PREPARED.npz'),screening_sha256=sha(D/'SCREENING.json'),review_masks_sha256=sha(a.out/'REVIEW_MASKS.npz'),
    proper_name_classification_corrected=True,geometry_only_edge_hold_not_accuracy_buffer=True,
    holds={k:dict(cells=int(data[k].sum()),projected_km2=int(data[k].sum())/400) for k in ('mapped_process_hold','visible_works_hold','occluded_review_hold','mapped_edge','unresolved_parent_hold','screened_hold_union')},
    qualified_measurement_cells=0,source_resolution_requirement_met=True,retained_cell_step_m=25,effective_input_overview_m=16,analysis_step_m=50,
    vertical_datum='NZVD2016 per LINZ national product, local absolute error uncalibrated',
    native_checksum_scope='Frozen STAC items checked; whole remote COG checksums were not read back',
    remaining_qualification=spec['unresolved'],imagery_screening_complete=False,D02_core_delineated=False,D11_apex_toe_delineated=False,
    qualified_banks=0,admitted_area_km2=0,terrain_attempts=0,full_lp_plate_held=True)
save(a.out/'REPORT.json',report)
