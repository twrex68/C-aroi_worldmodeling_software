"""Independent saved-field checks for native cuts and surrounding valley grade."""
from pathlib import Path
import gc
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_saral_native_bank_source_v1 as deps
import carrand_saral_terrain_reader_v9 as reader
import saral_mapped_relief_v1 as relief
PROFILE=PKG/'profiles/saral_valley_grade_verify_v2.json'

def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];return load_json(ROOT/r['path'])
def arrays(r,keys=None):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in (keys or f.files)}
def difference_grade(d,step):
    return max(float(abs(np.diff(d,axis=0)).max())/step,float(abs(np.diff(d,axis=1)).max())/step,float(abs(d[1:,1:]-d[:-1,:-1]).max())/(step*2**.5),float(abs(d[1:,:-1]-d[:-1,1:]).max())/(step*2**.5))

def worker(report):
    p=load_json(PROFILE);docs={k:read(r) for k,r in p['inputs'].items() if k!='manifest'}
    r=p['inputs']['manifest'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    c=arrays(docs['context']['payload']);g=arrays(docs['grade']['payload']);first=arrays(docs['first_grade']['payload'],['lowering_m']);cut=c['cut_m'];z=g['graded_m'];delta=cut-z;active=delta>1e-8;step=docs['context']['grid']['step_km'];checks={}
    for field in ['wet','bank_core','protected','mean_held']:
        checks[field+'_height_exact']=bool(np.array_equal(z[c[field]],cut[c[field]]))
    checks['nonfeatures_exact']=bool(np.array_equal(z[c['feature_weight']==0],cut[c['feature_weight']==0]))
    checks['outer_edges_exact']=bool(np.array_equal(z[[0,-1],:],cut[[0,-1],:]) and np.array_equal(z[:,[0,-1]],cut[:,[0,-1]]))
    checks['finite_and_no_raising']=bool(np.isfinite(z).all() and np.all(z<=cut))
    checks['stored_lowering_exact']=bool(np.array_equal(delta,g['lowering_m']))
    plain=cut-(1-c['influence'])*(c['source_m']-c['regional_m']);checks['no_new_plain_floor_violation']=bool(np.all(z[active]>=plain[active]-1e-8))
    # Reconstruct connectivity independently, sorted by actual final height.
    parent=g['parent'].ravel();heights=z.ravel();connected=(c['wet']|c['bank_core']).ravel().copy();minimum_margin=np.inf
    for q in np.argsort(heights,kind='stable'):
        par=parent[q]
        if par<0:continue
        if par>=len(parent):raise ValueError('Invalid parent')
        dy=q//z.shape[1]-par//z.shape[1];dx=q%z.shape[1]-par%z.shape[1]
        if max(abs(dy),abs(dx))!=1:raise ValueError('Non-adjacent parent')
        distance=np.hypot(dy,dx)*step;drop=heights[q]-heights[par]
        connected[q]=connected[par] and drop>=docs['grade']['parameters']['minimum_grade_m_per_km']*distance-1e-8
        if active.ravel()[q]:minimum_margin=min(minimum_margin,float(drop/distance))
    checks['every_changed_node_has_downhill_bank_path']=bool(connected[active.ravel()].all())
    checks['all_changes_inside_20km_paths']=bool(np.all(g['path_km'][active]<=20+1e-8))
    slope=difference_grade(delta,step);checks['additional_neighbour_grade_bounded']=slope<=60.01
    stats=dict(changed_points=int(active.sum()),minimum_parent_drop_m_per_km=minimum_margin,maximum_additional_neighbour_grade_m_per_km=slope,first_candidate_additional_neighbour_grade_m_per_km=difference_grade(first['lowering_m'],step),maximum_additional_lowering_m=float(delta.max()),mean_additional_lowering_m=float(delta[active].mean()),protected_feature_points=int(np.sum((c['feature_weight']>0)&c['protected'])))
    bank=arrays(docs['native_bank']['payload']);prior=arrays(docs['prior_bank']['payload']);diag=arrays(docs['diagnostics']['payload']);feat=bank['bank_source_kind']==2
    checks['all_637_feature_targets_exact']=bool(feat.sum()==637 and np.array_equal(bank['bank_target_m'][feat],diag['proposed_feature_join_m'][feat]))
    checks['other_native_targets_exact']=bool(np.array_equal(bank['bank_target_m'][~feat],prior['bank_target_m'][~feat],equal_nan=True))
    checks['source_protection_exact']=bool(np.array_equal(bank['bank_source_protected'],prior['bank_source_protected']))
    checks['native_feature_and_mean_gates_resolved']=not bool(bank['bank_requires_feature_fit'].any() or bank['bank_requires_mean_fit'].any())
    yx=bank['native_yx'][feat].copy();target=bank['bank_target_m'][feat].copy();baseline=bank['regional_support_m'][feat].copy();oldshape=bank['bank_shape_target_m'][feat].copy();oldinfluence=bank['bank_influence'][feat].copy()
    del c,g,first,cut,z,delta,active,parent,heights,connected,plain,bank,prior,diag;gc.collect()
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);r=t.sample_native(*yx.T)
    error=float(np.max(abs(r['bank_target_m']-target)))
    y,x=yx.T;coords=[(y-t.origin[0])/t.step,(x-t.origin[1])/t.step]
    oldbase=map_coordinates(t.mapped_relief.oldbase,coords,order=1,mode='nearest');newbase=map_coordinates(t.coarse,coords,order=1,mode='nearest')
    diagnostic_rise=np.maximum(baseline-oldbase.astype(float),0);preview_rise=np.maximum(newbase-oldbase,0).astype(float)
    relief_difference=preview_rise-diagnostic_rise-(newbase.astype(float)-baseline)
    predicted=(1-r['bank_influence'])*relief_difference
    roundoff_error=float(np.max(abs(r['bank_target_m']-target-predicted)))
    ulp_bound=float(np.max(np.spacing(np.maximum(abs(newbase),abs(oldbase)).astype(np.float32))))
    checks['reader_bank_shape_and_influence_exact']=bool(np.array_equal(r['bank_shape_target_m'],oldshape) and np.array_equal(r['bank_influence'],oldinfluence))
    checks['native_cut_difference_explained_by_float32_carry']=roundoff_error<1e-8
    checks['native_cut_agreement_within_source_ulp']=bool(error<=ulp_bound and r['bank_feature_fit_applied'].all() and not r['bank_requires_feature_fit'].any())
    stats.update(native_reader_maximum_cut_difference_m=error,source_float32_ulp_bound_m=ulp_bound,unexplained_carry_difference_m=roundoff_error)
    stats['precision_note']='The accepted review computes max(new32-old32,0) before promotion, while native diagnostics subtract the float64-promoted new datum. The difference is measured and explained, not called bit-exact. The accepted visual replay is separately tested at 1e-8 m.'
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=stats,inputs=p['inputs'],scope='Independent complete 500 m grading-field downhill-path and preservation proof, plus all 637 adopted native cut controls through actual combined reader v9. Fine continuous routing, regenerated mountain detail and production-stage propagation are not certified by this receipt.'))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(reader.__file__),Path(relief.__file__),Path(deps.__file__),*[Path(m.__file__) for m in deps.MODULES]]))
