"""Separate DTM vegetation uncertainty from a demonstrated eligibility gap.

Preserves every strict-screen hold. The no-tree variant is a sensitivity bound,
not a released landscape or relaxed source mask. Reuses frozen gs13 arrays.
"""
import argparse,hashlib,json,sys,traceback
from pathlib import Path
import numpy as np
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root;D=R/'ChatGPT/world_model/evidence/gs13';G=R/'ChatGPT/world_model/evidence/gc13'
sys.excepthook=lambda k,v,t:(a.out/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[D/'binding_r1/out/REPORT.json',D/'binding_r1/out/SCREENING.npz',G/'integrate_r1/out/GUADIX_ROLES.npz',G/'integrate_r1/out/REPORT.json',G/'canterbury_r3/out/STRUCTURAL_SUPPORT.npz',G/'canterbury_r3/out/REPORT.json']
rep=read(paths[0]);old=read(paths[3]);c=read(paths[5])
with np.load(paths[1]) as q:m={k:q[k] for k in q.files}
with np.load(paths[2]) as q:base={k:q[k] for k in q.files}
non_tree=np.logical_or.reduce([m[k] for k in ('unknown','built','water','wetland','snow')])
potential=base['numeric']&~(base['partial_hold']|non_tree)
tree_only=potential&m['tree'];assert np.array_equal(potential&~tree_only,m['landscape_context'])
table=[]
for f in old['guadix']['feature_table']:
    if f['role']!=1:continue
    v=(base['unit_id']==f['OBJECTID'])&base['fan_candidate']
    table.append(dict(objectid=f['OBJECTID'],old_candidate_cells=int(v.sum()),strict_screen_cells=int((v&m['fan_candidate']).sum()),
        vegetation_flagged_cells=int((v&m['tree']).sum()),crop_flagged_cells=int((v&m['crop']).sum()),other_screen_cells=int((v&non_tree).sum())))
rgb=np.zeros((3900,3900,3),np.uint8)
for p in rep['image']['tiles']:
    x,y,w,h=p['window'];rgb[y:y+h,x:x+w]=np.array(Image.open(R/p['path']).convert('RGB'))
windows=[]
for y,x in zip(*np.where(m['fan_candidate_1000m'])):
    box=[(int(x)-15)*5,(int(y)-15)*5,155,155];xx,yy,w,h=box
    p=a.out/f'fan_window_{y}_{x}_raw.png';Image.fromarray(rgb[yy:yy+h,xx:xx+w]).save(p)
    windows.append(dict(row=int(y),col=int(x),objectid=int(base['unit_id'][y,x]),path=p.relative_to(R).as_posix(),sha256=sha(p),image_window=box,qualified=False))
with np.load(paths[4]) as q:struct={k:q[k] for k in q.files}
lead=np.zeros_like(struct['registered_windows']);scree=lead.copy()
for w in c['windows']:
    if not w['intersections']['folds']:continue
    assert w['component'] in (232,277)
    (lead if w['component']==232 else scree)[w['row'],w['col']]=True
assert lead.sum()==2 and scree.sum()==5 and np.array_equal(lead|scree,struct['fold_crossing'])
np.savez_compressed(a.out/'SENSITIVITY_AND_ROLES.npz',potential_context_before_tree_hold=potential,tree_only_uncertainty=tree_only,
    canterbury_grassy_fold_lead=lead,canterbury_bare_scree_fold_lead=scree,qualified_guadix=np.zeros_like(potential),qualified_canterbury=np.zeros_like(lead))
out=dict(status='SCREENING_DECISIONS_NOT_SOURCE_ADMISSION',inputs=[dict(path=p.relative_to(R).as_posix(),sha256=sha(p)) for p in paths],
    dtm_tree_interpretation='Ground-class DTM lineage does not make present tree crowns a measured terrain bias. Tree cover flags inspection/filtering uncertainty; the strict mask stays intact. Imagery also shows forestry tracks/contour modification requiring separate works mapping.',
    strict_context_km2=float(m['landscape_context'].sum()*.0025),potential_context_before_tree_hold_km2=float(potential.sum()*.0025),tree_only_uncertainty_km2=float(tree_only.sum()*.0025),
    area_gap_decision='The strict screen is below 1000 km2, but no final eligibility/quality deficit is established until DTM vegetation and mapped works are adjudicated. No further elevation acquisition released by this sensitivity.',
    fan_features=table,remaining_registered_fan_windows=windows,
    canterbury=dict(grassy_fold_windows=2,bare_scree_fold_windows=5,all_windows_unqualified=True,
        next='Prioritize component232 older dissected structural-spur hypothesis; keep277 as mixed bedrock/scree context until its local glacial/structural role is resolved. Neither line intersections nor lowland adjacency alone establishes D02-front.'),
    source_use='Product/rights/lineage verified for screening; full source admission and numerical descriptor targets remain open. Generic accuracy is not local error; WCS radiance-unit conflict remains visible.',
    qualified_area_km2=0,source_admissions=0,qualified_banks=0,layouts=0,terrain_attempts=0,
    mask_path=(a.out/'SENSITIVITY_AND_ROLES.npz').relative_to(R).as_posix(),mask_sha256=sha(a.out/'SENSITIVITY_AND_ROLES.npz'))
(a.out/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:out[k] for k in ('strict_context_km2','potential_context_before_tree_hold_km2','tree_only_uncertainty_km2','remaining_registered_fan_windows')}))
