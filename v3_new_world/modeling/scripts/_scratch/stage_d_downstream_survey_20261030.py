"""Saved-input survey extending bed_full_contacts_20261030, no terrain execution.
REUSE CHECK: inspected installed seam7/glacial10/F11, runner35 contracts,
CODE_INTEGRATION_RECORD_2026-10-19 and bed_full_contacts. Reuse installed
component/geometry/ice-source definitions; pilot seam8/glacial15 are uninstalled
reference candidates and cannot be imported as a second pipeline.
"""
import hashlib,json,os,time,sys
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_glacial_v10 as G
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';start=time.perf_counter()
receipt=ev/('downstream_native_interfaces_20261030.json' if '--native-interfaces' in sys.argv else 'stage_d_downstream_survey_20261030.json');assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
if '--native-interfaces' in sys.argv:
    field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
    terrain=rf/'drainage_integrity_20261030_lone225_local_v7_lp/lp_elev_integrity.npy'
    partition=rf/'partition_20260924_v17d_lp/lp_partition.npz'
    with np.load(field) as f:
        cls=f['source_cls'];lake=f['source_lake_id'];wet=f['source_selected_water'];minimum=f['source_minimum_land_height_m']
        prot=f['protect'];outlets=f['outlets'];island=f['source_water_island'];body=f['source_water_body_code'];zs=f['z_start']
    with np.load(partition) as p:oldcls=p['cls'];oldlake=p['lake_id']
    legacy_predicate=np.isin(cls,(0,1,2))|(lake>0);missing=wet&~legacy_predicate;physical=legacy_predicate|wet
    z=np.load(terrain,mmap_mode='r')
    hist=lambda a:{str(k):int(n) for k,n in zip(*np.unique(a,return_counts=True))}
    checks=dict(selected_water_exact=bool(np.array_equal(z[wet],zs[wet])),minimum_violations=int((z<minimum).sum()),
        physical_water_minimum_overlap=int((physical&np.isfinite(minimum)).sum()),physical_water_island_overlap=int((physical&island).sum()),
        unmatched_selected_held=bool(prot[missing].all()),unmatched_selected_outlets=int(outlets[missing].sum()))
    assert checks['selected_water_exact'] and checks['minimum_violations']==0 and checks['physical_water_minimum_overlap']==0 and checks['physical_water_island_overlap']==0
    costs=[]
    for name in ('seam_grade_20260929_r1_lp','glacial_20260929_r1_lp','heights_v17_20260929_r1_lp','drainage_integrity_20260929_r1_lp','routing_qa_20261001_c2_lp','interiors_a_20261003_m2_ela_tarem','interiors_b_20261003_m2_ela_tarem','interiors_b2_20261003_m2_ela_tarem'):
        d=rf/name;pv=read(d/'PROVENANCE.json');files=[p for p in d.iterdir() if p.is_file()]
        costs.append(dict(generation=name,seconds=pv['run']['seconds'],files=len(files),bytes=sum(p.stat().st_size for p in files)))
    result=dict(status='INTERFACE_AUDIT_ONLY_NOT_ROUTING',source_sha256=sha(field),terrain_sha256=sha(terrain),partition_sha256=sha(partition),
        class_changes=int((cls!=oldcls).sum()),lake_id_changes=int((lake!=oldlake).sum()),lake_membership_changes=int(((lake>0)!=(oldlake>0)).sum()),
        selected_water_cells=int(wet.sum()),selected_water_missing_from_old_predicate=int(missing.sum()),unmatched_classes=hist(cls[missing]),unmatched_body_codes=hist(body[missing]),
        checks=checks,measured_prior_costs=costs,seconds=time.perf_counter()-start,
        limitations='Read-only source interface and prior-cost audit. Explicit selected water includes flowing water; lake IDs alone are not a wet mask. No downstream generation, route proof, or new terrain approval.')
    with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result));raise SystemExit(0)
out=rf/'mountain_lem_20261029_bed_review_v62_lp';report=read(out/'report.json');audit=read(ev/'bed_full_contacts_20261030.json');row=next(r for r in audit['rows'] if r['lone']==225)
field=rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz'
with np.load(field) as f:cls=f['source_cls'];fam=f['family'];prot=f['protect'];minimum=f['source_minimum_land_height_m'];lake=f['source_lake_id']
H,W=cls.shape;geo=SG.sheet_geom('lp',H,W);a,b,c,d=row['bbox'];dy,dx=geo.step_at((a+c)/2,(b+d)/2)
with np.load(rf/report['partition']/'lp_partition.npz') as f:legacy=f['cls'];legacy_lake=f['lake_id']
class_diff=int(np.count_nonzero(cls!=legacy));lake_diff=int(np.count_nonzero(lake!=legacy_lake))
labels,n=nd.label(cls==5,np.ones((3,3),bool));m=labels[a:c,b:d]==225;assert int(m.sum())==row['full_footprint_cells']
z=np.load(out/'lp_lem.npy',mmap_mode='r');dom=np.load(out/'lp_lem_domain.npy',mmap_mode='r')
overlay=rf/'glacial_overlay_20260920_v1/lp_glacial.npz';l8=rf/'l8_routing_20260924_v16_p2d_lp/lp_l8.npz'
with np.load(overlay) as f:gflag=G.blocks_to_px(f['glacial'].astype('uint8'),H,W).astype(bool)
with np.load(l8) as f:swe=np.nan_to_num(np.asarray(f['swe_peak_mm'],np.float32),nan=0.)
assert swe.shape==(H,W)
rows=[]
for collar in (0,35,100):
    py,px=int(np.ceil(collar/dy)),int(np.ceil(collar/dx));y0,x0,y1,x1=max(0,a-py),max(0,b-px),min(H,c+py),min(W,d+px);ss=np.s_[y0:y1,x0:x1]
    subject=labels[ss]==225;active=dom[ss]&~prot[ss];top=subject&(z[ss]>=float(z[a:c,b:d][m].max())-.5)
    # Source predicates copied from installed G.main; no routing or carving is run.
    ice_flag=gflag[ss]&active&~top;ice_family=np.isin(fam[ss],(8,17))&active&~top;ice_swe=(swe[ss]>=G.SWE_G)&dom[ss];ice=ice_flag|ice_family|ice_swe
    rows.append(dict(collar_km=collar,bbox=[y0,x0,y1,x1],complete_lone_cells=int(subject.sum()),class_differences=int(np.count_nonzero(cls[ss]!=legacy[ss])),
        lake_differences=int(np.count_nonzero(lake[ss]!=legacy_lake[ss])),lone_protected=int((subject&prot[ss]).sum()),summit_top_cells=int(top.sum()),
        source_ice_cells=int(ice.sum()),source_ice_on_lone=int((ice&subject).sum()),ice_flag_on_lone=int((ice_flag&subject).sum()),ice_family_on_lone=int((ice_family&subject).sum()),
        ice_swe_on_lone=int((ice_swe&subject).sum()),swe_lone_min_max=[float(swe[ss][subject].min()),float(swe[ss][subject].max())],
        families_on_lone={int(v):int(np.count_nonzero(fam[ss][subject]==v)) for v in np.unique(fam[ss][subject])},
        active_domain_edge_cells=int(active[0].sum()+active[-1].sum()+active[1:-1,0].sum()+active[1:-1,-1].sum()),
        finite_minimum_on_lone=int((subject&np.isfinite(minimum[ss])).sum())))
result=dict(status='SAVED_INPUT_SURVEY_ONLY',seconds=time.perf_counter()-start,subject=dict(generation=out.name,lone=225,bbox=row['bbox']),
    source_sha256=sha(field),report_sha256=sha(out/'report.json'),ice_overlay_sha256=sha(overlay),l8_sha256=sha(l8),sheet_class_differences=class_diff,sheet_lake_differences=lake_diff,
    inspected_producers={name:sha(root/'v3_new_world/modeling/scripts'/name) for name in ('l3_seam_grade_v7.py','l3_glacial_v10.py','l3_plains_stage_v11.py')},rows=rows,
    limitations='No downstream stage, drainage network, complete catchment proof or morphology prediction. L8 ice proxy is historical. Local class equality cannot qualify whole-sheet source binding.')
with receipt.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
