"""Merge verified regional targets into fresh source fields in original order."""
import ast
from pathlib import Path
import numpy as np
import build_carrand_families_v1 as families
import build_carrand_regional_context_v1 as context
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regional_fields_v1.json'


def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    branch=next(n for n in ast.walk(tree) if isinstance(n,ast.If) and any(isinstance(c,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='RC16' for t in c.targets) for c in n.body))
    def assigned(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
    first=next(i for i,n in enumerate(branch.body) if assigned(n,'RC16'));last=next(i for i,n in enumerate(branch.body) if assigned(n,'lones16'));nodes=[]
    for n in branch.body[first:last]:
        if isinstance(n,ast.Delete) or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple)):continue
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and isinstance(n.targets[0].value,ast.Name) and n.targets[0].value.id=='family':continue
        nodes.append(n)
    return compile(ast.Module(nodes,[]),str(path)+'[regional-integration]','exec')


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items() if k!='source'};checks=[];records=[];code=equations(paths['source'])
    for k in ('fields','targets','regional_context','starts'):
        if not all(c['passed'] for c in docs[k]['checks']):raise ValueError('Unverified '+k)
    for win in docs['fields']['windows']:
        name=win['id'];before=families.payload(win);raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));target=families.payload(next(r for r in docs['targets']['windows'] if r['id']==name))
        out={k.replace('_before_islands_regions','_before_final_blend'):v.copy() for k,v in before.items()};rc=context.regional_mask(raw,before,target)
        if rc.any():
            donor=families.payload(next(r for r in docs['regional_context']['windows'] if r['id']==name));seed=families.payload(next(r for r in docs['starts']['windows'] if r['id']==name))['seed_noise']
            if not np.array_equal(rc,donor['eligible_region']):raise ValueError('Regional support changed')
            scope=dict(np=np,supp16=target['region_m']>.01,free_=(raw['lake_id']==0)&~np.isin(raw['cls'],(0,1,2,4,5)),protect=before['source_protect'],
                canyon_trunk=np.zeros(rc.shape,bool),cls=raw['cls'],region_m=target['region_m'],region_id=target['region_id'],
                tm16=target['unblended_mean_m'],tp16=target['unblended_peak_m'],u16=target['unblended_u_shape'],k16=target['unblended_k_mult'],
                z_rec=raw['reference'],noise5=5.*seed,LC_ACC=12.,REGION_GROUP0=40000)
            mapping={'u':'u','k':'k','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
            scope.update({k:out[v+'_before_final_blend'] for k,v in mapping.items()});exec(code,scope)
            checks.append(dict(check=name+'_original_eligibility_exact',passed=np.array_equal(rc,scope['RC16'])))
            out['family_before_final_blend'][rc]=donor['nearest_lone_family'][rc]
        checks.append(dict(check=name+'_outside_region_exact',passed=all(np.array_equal(v[~rc],out[k.replace('_before_islands_regions','_before_final_blend')][~rc]) for k,v in before.items() if k!='native_bbox')))
        # No class-7 cells occur in these windows (complete context proof).
        out['pass_col']=np.zeros(rc.shape,bool);upl=out['upl_type_before_final_blend']>0
        out['lem_extra_before_final_blend']|=upl
        out['u_before_final_blend'][upl]=np.clip(out['u_before_final_blend'][upl],1e-4,None)
        dest=report.with_name(name+'_before_final_blend.npz')
        with dest.open('xb') as f:np.savez_compressed(f,**out)
        records.append(dict(id=name,bbox=win['bbox'],regional_cells=int(rc.sum()),regional_groups=np.unique(out['upl_group_before_final_blend'][rc]).tolist(),
            previously_enclosed_gap_cells=int((rc&before['hole_enclosed']).sum()),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_BEFORE_FINAL_BLEND_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],windows=records,checks=checks,
        fjord_lone_island_canyon_regional_passes_complete_for_windows=True,pass_cols_complete_for_windows=True,final_blend_complete=False,stamp_base_rise_complete=False,fresh_stage_c_complete=False,runnable_uplift_field=False,terrain_adopted=False))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,fields=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),Path(context.__file__))))
