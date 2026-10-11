"""Full Carrand-area global cluster identities without storing unused noise fields."""
import ast
import inspect
from pathlib import Path
import textwrap
import numpy as np
from scipy import ndimage as ndi
import carrand_source_context_v1 as context
import carrand_lone_membership_v1 as membership
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_area_membership_v1.json'


def ownership_scan():
    # Only remove the return-window float32 allocation/copy. Global membership,
    # labeling, acceptance, normalization and dependency checks are unchanged.
    node=ast.parse(textwrap.dedent(inspect.getsource(membership.scan))).body[0]
    for n in ast.walk(node):
        if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='windows' for t in n.targets):n.value=ast.List([],ast.Load())
    scope=dict(np=np,ndi=ndi,ReturningComponents=membership.ReturningComponents,final_map=membership.final_map)
    exec(compile(ast.fix_missing_locations(ast.Module([node],[])),__file__+'[ownership-only-scan]','exec'),scope)
    return scope['scan']


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    g=load_json(paths['provinces']);prior=load_json(paths['membership']);box=cfg['native_bbox'];px=(g['dy_km']+g['dx_km'])/2
    s=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    stat,unused,labels,accepted=ownership_scan()(s,[box],px,rows=64);checks=[]
    checks.append(dict(check='complete_global_memberships_exact',passed=stat['components']==prior['components']))
    checks.append(dict(check='complete_global_normalization_exact',passed=stat['eligible_membership_global_max']==prior['eligible_membership_global_max']))
    checks.append(dict(check='unused_float_windows_not_allocated',passed=unused==[]))
    for win in prior['windows']:
        b=win['bbox'];sl=(slice(b[0]-box[0],b[1]-box[0]),slice(b[2]-box[2],b[3]-box[2]));old=families.payload(win)
        checks.append(dict(check=win['id']+'_source_membership_replay',passed=np.array_equal(labels[0][sl],old['candidate_component']) and np.array_equal(accepted[0][sl],old['accepted_cluster'])))
    p=report.with_name('CARRAND_AREA_MEMBERSHIP_v1.npz')
    with p.open('xb') as f:np.savez_compressed(f,candidate_component=labels[0],accepted_cluster=accepted[0],native_bbox=np.asarray(box,np.int32))
    for k,pth in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(pth)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_AREA_MEMBERSHIP_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],bbox=box,checks=checks,**stat,payload=dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p)),scope='Full-area cluster membership/identity only. Fjord/island/region/protection precedence must still be applied.',fresh_stage_c_complete=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,membership=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(context.__file__),Path(membership.__file__),Path(families.__file__))))
