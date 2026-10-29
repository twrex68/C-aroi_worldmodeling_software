"""Saved-prefix continuation of lone_fit_saved_audit_20261028; no fitted probes.
REUSE CHECK: retained reports supply shape screens; saved arrays supply actual
cores/crests. Compare equal five-step durations and separately retain v61 full.
"""
import hashlib,json,os,sys,time,traceback
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
import cearoi_s12_sheet_geom_v1 as SG
root=Path(__file__).resolve().parents[4]; rf=root/'v3_new_world/modeling/intermediates/rf1'; ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'; started=time.perf_counter()
receipt=ev/'bed_prefix_core_audit_20261029.json'; assert not receipt.exists()
def failed(kind,value,tb):
    with receipt.with_suffix('.failure.json').open('x',encoding='utf-8') as f:
        json.dump(dict(passed=False,error=''.join(traceback.format_exception(kind,value,tb))),f,indent=2);f.flush();os.fsync(f.fileno())
sys.excepthook=failed
assert json.loads((ev/'bed_prefix5_readback_20261029.json').read_text())['passed']
paths=[rf/'mountain_lem_20261027_lp_candidatefirst_prefix5_v61',rf/'mountain_lem_20261029_lp_bed_prefix5_v62',rf/'mountain_lem_20261027_candidatefirst_full_v61_lp']
reports=[json.loads((p/'report.json').read_text()) for p in paths]
z=[np.load(p/'lp_lem.npy',mmap_mode='r') for p in paths]; raw=[np.load(p/'lp_lem_raw.npy',mmap_mode='r') for p in paths[:2]]
prepared=[np.load(p/'lp_lem_start.npy',mmap_mode='r') for p in paths[:2]]
with np.load(rf/'uplift_field_20261029_bed_completion_c35_lp/lp_uplift_field.npz') as f:
    cls=f['source_cls']; reference=f['source_reference_m']; targets=f['lone_target']; protect=f['protect']; active=f['u_shape']>0
labels,n=nd.label(cls==5,np.ones((3,3),bool)); geo=SG.sheet_geom('lp',*cls.shape)
assert n==reports[1]['lone_prominence_v19']['lones']
old_fail={int(r['lone']) for r in reports[2]['lone_summit_list']}; new_fail={int(r['lone']) for r in reports[1]['lone_summit_list']}
truncated=reports[1]['lone_summit_violations']>len(reports[1]['lone_summit_list'])
screens=[{int(r['lone']):r for r in p['lone_prominence_v19']['all_rows']} for p in reports]
rows=[]
for ident,sl in enumerate(nd.find_objects(labels),1):
    full=labels[sl]==ident; m=full&~protect[sl]&active[sl]
    if not m.any():continue
    sy,sx=np.unravel_index(np.argmax(np.where(m,reference[sl],-np.inf)),m.shape); cy,cx=sl[0].start+sy,sl[1].start+sx
    dy,dx=geo.step_at(cy,cx); stages=[]
    for j,a in enumerate(z):
        local=a[sl]; py,px=np.unravel_index(np.argmax(np.where(m,local,-np.inf)),m.shape)
        hp=local-nd.gaussian_filter(np.asarray(local,float),(5/dy,5/dx))
        stages.append(dict(stage=('old_prefix5','bed_prefix5','old_full')[j],core_m=float(local[sy,sx]),maximum_m=float(local[py,px]),
            crest_yx=[int(sl[0].start+py),int(sl[1].start+px)],core_deficit_m=float(local[py,px]-local[sy,sx]),
            crest_from_core_km=float(np.hypot((py-sy)*dy,(px-sx)*dx)),highpass_5km_std_m=float(hp[m].std()),
            inherited_shape_screen={k:screens[j].get(ident,{}).get(k) for k in ('spike_m','crater_dom_m','moat_dom_m','shape_ok_dom','prom_ok')}))
    rows.append(dict(lone=ident,original_full_finding=ident in old_fail,current_summit_finding=(True if ident in new_fail else None if truncated else False),
        source_yx=[int(cy),int(cx)],full_footprint_cells=int(full.sum()),active_cells=int(m.sum()),
        bbox=[sl[0].start,sl[1].start,sl[0].stop,sl[1].stop],source_core_target_m=float(targets[cy,cx]),
        prepared_core_m=[float(a[cy,cx]) for a in prepared],raw_core_m=[float(a[cy,cx]) for a in raw],stages=stages))
routes=[json.loads((p/'pass_routes_v19.json').read_text()) for p in paths]
route16=[next(r for r in rr if r['id']==16) for rr in routes]
result=dict(schema='saved-bed-prefix-core-comparison-v1',seconds=time.perf_counter()-started,diagnostic_only=True,terrain_accepted=False,
    source_rule='Original cores/ridges rise with the locally raised bed before carving',equal_duration_comparison='old_prefix5 versus bed_prefix5',
    original_full_findings=sorted(old_fail),new_prefix_findings=sorted(new_fail),original_findings_still_flagged=sorted(old_fail&new_fail),
    summit_violation_counts=[p['lone_summit_violations'] for p in reports],new_report_list_truncated=truncated,
    new_findings_outside_original=sorted(new_fail-old_fail),producer_gates=reports[1]['gates'],current_summit_rows=reports[1]['lone_summit_list'],
    pass_summaries=[p['pass_saddles_v19']['summary'] for p in reports],pass16_routes=route16,rows=rows,
    limitation='Five steps cannot establish full-duration morphology. High-pass values and inherited shape tests are screens, not landform acceptance.')
with receipt.open('x',encoding='utf-8') as f:
    json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
