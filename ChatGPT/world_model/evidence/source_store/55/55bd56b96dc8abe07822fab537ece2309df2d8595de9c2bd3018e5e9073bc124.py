"""Bind the accepted grade at native source cells and existing bank controls."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
import carrand_saral_terrain_reader_v11 as reader
import carrand_saral_terrain_reader_v9 as prior
import saral_valley_grade_reader_v1 as grade_reader
import build_saral_valley_context_v1 as context
from adopt_saral_feature_cuts_v2 import read, arrays
PROFILE = PKG/'profiles/saral_valley_grade_adoption_v2.json'


def worker(report):
    p = load_json(PROFILE); ap = read(p['inputs']['approval']); assert ap['approved']
    manifest = read(p['inputs']['terrain'])
    t = reader.SaralSystemTerrain(ROOT/p['inputs']['terrain']['path'])
    g = t.valley_grade
    corners = np.array([[x, y] for x in [g.x[0], g.x[-1]] for y in [g.y[0], g.y[-1]]])
    y, x = t.saral.native(context.inverse(corners, g.c, g.e, g.n, t.saral.radius))
    bbox = [int(np.floor(y.min()))-3, int(np.ceil(y.max()))+4,
            int(np.floor(x.min()))-3, int(np.ceil(x.max()))+4]
    controls = []; targets = []; lowerings = []; checks = {}
    for y0 in range(bbox[0], bbox[1], 8):
        yy, xx = np.mgrid[y0:min(y0+8, bbox[1]), bbox[2]:bbox[3]]
        yy = yy.ravel(); xx = xx.ravel(); z = t.sample_native(yy, xx)
        use = z['valley_grade_applied']
        controls.append(np.column_stack([yy[use], xx[use]])); targets.append(z['valley_grade_target_m'][use])
        lowerings.append(z['valley_grade_lowering_m'][use])
    native = np.concatenate(controls); target = np.concatenate(targets); lowering = np.concatenate(lowerings)
    oldc = read(p['inputs']['native_bank']); old = arrays(oldc['payload']); a = {k:v.copy() for k,v in old.items()}
    y,x = a['native_yx'].T; delta = np.zeros(len(y))
    for st in range(0,len(y),1024):
        z = t.sample_native(y[st:st+1024],x[st:st+1024]); delta[st:st+1024] = z['valley_grade_lowering_m']
    applied = delta > 0
    # Retain the native cut's established float64 carry representation, rather
    # than concealing the already-audited 0.031 mm preview/native difference.
    a['bank_target_m'][applied] -= delta[applied]
    a['valley_grade_lowering_m'] = delta; a['valley_grade_applied'] = applied
    for k,v in old.items():
        use = ~applied if k == 'bank_target_m' else np.ones(len(y),bool)
        checks[k+'_unaffected_exact'] = bool(np.array_equal(a[k][use],v[use],equal_nan=True))
    checks['no_new_unresolved_gate'] = not bool(a['bank_requires_feature_fit'].any() or a['bank_requires_mean_fit'].any())
    checks['finite_native_controls'] = bool(np.isfinite(target).all() and np.isfinite(a['bank_target_m']).all())
    checks['nonempty_surrounding_native_controls'] = len(native)>0
    checks['only_mapped_bank_controls_graded'] = bool(np.all(a['bank_feature_fit_applied'][applied]))
    src = report.parent/'SARAL_NATIVE_VALLEY_SOURCE_v2.npz'
    with src.open('xb') as f: np.savez_compressed(f,native_yx=native,target_m=target,additional_lowering_m=lowering)
    bank = report.parent/'SARAL_NATIVE_BANK_SOURCE_v6.npz'
    with bank.open('xb') as f: np.savez_compressed(f,**a)
    refs = {}
    for name,path,n in [('valley_source',src,len(native)),('bank_source',bank,len(y))]:
        rec = path.with_suffix('.json')
        write_new_json(rec,dict(inputs=p['inputs'],payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)),
            passed=all(checks.values()),checks=checks,source_controls=n,approved=True,terrain_adopted=False,
            scope='Accepted source-shape controls for fresh terrain assembly; water/inner-bank/protection/mean priority retained. Complete production stages and hydrology remain unfinished.'))
        refs[name] = dict(path=rec.relative_to(ROOT).as_posix(),**file_identity(rec))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,**refs,native_context_bbox=bbox,
        native_valley_controls=len(native),native_bank_controls_graded=int(applied.sum()),
        maximum_native_lowering_m=float(lowering.max()),mean_native_lowering_m=float(lowering.mean())))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,prior,grade_reader,context]]))
