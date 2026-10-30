"""Saved-input survey extending bed_full_contacts_20261030, no terrain execution.
REUSE CHECK: inspected installed seam7/glacial10/F11, runner35 contracts,
CODE_INTEGRATION_RECORD_2026-10-19 and bed_full_contacts. Reuse installed
component/geometry/ice-source definitions; pilot seam8/glacial15 are uninstalled
reference candidates and cannot be imported as a second pipeline.
"""
import hashlib,json,os,time
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import l3_glacial_v10 as G
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4];rf=root/'v3_new_world/modeling/intermediates/rf1';ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025';start=time.perf_counter()
receipt=ev/'stage_d_downstream_survey_20261030.json';assert not receipt.exists()
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
    return h.hexdigest()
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
