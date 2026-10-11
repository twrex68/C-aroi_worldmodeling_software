"""Evaluate the actual C26 ordinary mountain-margin source equations."""
import ast
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_margin_fields_v1.json'

def original_equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    body=next(n.body for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='marg.any() and rng_c.any()')
    def assigned(n):return {t.id for t in n.targets if isinstance(t,ast.Name)} if isinstance(n,ast.Assign) else set()
    first=next(i for i,n in enumerate(body) if 'base_m' in assigned(n));last=next(i for i,n in enumerate(body) if 'n_hint' in assigned(n))
    # Whole-sheet noise has been normalized and certified in a separate bounded
    # run. Retain the source algebra; omit only its full-array noise allocation.
    selected=[n for n in body[first:last+1] if not (assigned(n)&{'nzm','nz6'}) and not isinstance(n,ast.Delete)]
    return compile(ast.Module(selected,[]),str(path)+'[ordinary-margin-equations]','exec')

def worker(report):
    p=load_json(PROFILE);r=p['inputs']['source'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];source=ROOT/r['path']
    c=read(p['inputs']['context']);n=read(p['inputs']['noise']);assert c['passed'] and n['passed'];a=arrays(c['payload']);noise=arrays(n['payload']);assert c['native_bbox']==n['native_bbox']
    mask=a['ordinary_margin'];my,mx=np.nonzero(mask);shape=mask.shape
    scope=dict(np=np,my=my,mx=mx,z_rec=a['reference_m'],dd=a['range_distance_km'][mask],hint=(a['range_back'][mask]|(a['district_family_warped'][mask]==5)),dmf=a['district_family_warped'][mask],n_ceil=a['nearest_ceiling_m'][mask].astype(float),n_fam=a['nearest_family'][mask],nzm=noise['margin_clipped_2'],nz6=noise['margin_start_clipped_2'],noise5=5.*noise['seed_noise'],smoothstep=lambda x:np.clip(x,0,1)**2*(3.-2.*np.clip(x,0,1)))
    for k in ['u','k','acc','dm','zs','ceiling']:scope[k]=np.full(shape,np.nan,np.float32)
    scope['family']=np.zeros(shape,np.uint8)
    exec(original_equations(source),scope)
    names=dict(u='u_shape',k='k_mult',acc='acc_crit_km2',dm='d_mult',zs='z_start',ceiling='ceiling',family='family')
    out={name:scope[k][mask] for k,name in names.items()};b=c['native_bbox'];yx=np.c_[my+b[0],mx+b[2]]
    checks=dict(nonempty_exact_margin_domain=len(yx)==c['ordinary_margin_cells'],all_fields_finite=all(np.isfinite(v).all() for v in out.values()),nonnegative_u=bool((out['u_shape']>=0).all()),range_family_preserved=bool(np.array_equal(out['family'],a['nearest_family'][mask])),no_protected_or_enclosed_cells=not bool(np.any(mask&(a['source_protect']|a['hole_enclosed']))))
    dest=report.parent/'SARAL_ORDINARY_MARGIN_FIELDS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_yx=yx,reference_m=a['reference_m'][mask],**out)
    grad=read(p['inputs']['native_grade']);g=arrays(grad['payload']);gy,gx=g['native_yx'].T;covered=mask[gy-b[0],gx-b[2]];classes=a['cls'][gy-b[0],gx-b[2]]
    stats=dict(ordinary_margin_cells=len(yx),hinterland_cells=int(scope['hint'].sum()),foothill_cells=int((~scope['hint']).sum()),accepted_native_grade_controls=len(covered),accepted_native_grade_controls_on_ordinary_margins=int(covered.sum()),accepted_native_grade_class_counts={str(int(k)):int(v) for k,v in zip(*np.unique(classes,return_counts=True))},start_min_max_m=[float(out['z_start'].min()),float(out['z_start'].max())],ceiling_min_max_m=[float(out['ceiling'].min()),float(out['ceiling'].max())])
    record=report.parent/'SARAL_ORDINARY_MARGIN_FIELDS_v1.json'
    write_new_json(record,dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),passed=all(checks.values()),checks=checks,measurements=stats,source_stage='C26 prefix through ordinary-margin equations',fresh_stage_c_complete=False,runnable_uplift_field=False,terrain_adopted=False,scope='Fresh source terms for every ordinary class-11 margin in the guarded Saral valley context. Range cells, upland precedence, final blending, approved geometry carry and downstream terrain evolution remain separate stages.'))
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=stats,fields=dict(path=record.relative_to(ROOT).as_posix(),**file_identity(record))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
