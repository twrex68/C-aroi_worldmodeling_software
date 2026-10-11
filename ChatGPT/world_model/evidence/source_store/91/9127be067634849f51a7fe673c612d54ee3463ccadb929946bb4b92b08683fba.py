"""Alternate full-native cluster scan and independent delivered-field formulas."""
from pathlib import Path
import numpy as np
import carrand_lone_membership_v1 as membership
import carrand_source_context_v1 as context
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_lone_verified_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(paths[k]) for k in ('fields','prior','context','membership','lone_context','noise','starts','provinces')};checks=[]
    def check(name,value,**more):checks.append(dict(check=name,passed=bool(value),**more))
    g=docs['provinces'];px=(g['dy_km']+g['dx_km'])/2.
    stream=context.Members({'cls':(paths['partition'],'cls'),'lake_id':(paths['partition'],'lake_id'),'protect':(paths['aux'],'protect'),'district':(paths['districts'],'lp')})
    stat,mem,labels,ok=membership.scan(stream,[r['bbox'] for r in docs['context']['windows']],px,rows=128)
    old=docs['membership'];check('all_global_components_alternate_strips',stat['components']==old['components'])
    check('global_eligible_normalization_exact',stat['eligible_membership_global_max']==old['eligible_membership_global_max'])
    for r,m,l,o in zip(old['windows'],mem,labels,ok):
        a=families.payload(r);check(r['id']+'_native_membership_exact',np.array_equal(a['membership'],m) and np.array_equal(a['candidate_component'],l) and np.array_equal(a['accepted_cluster'],o))
    for r in docs['fields']['windows']:
        name=r['id'];a=families.payload(r);b=families.payload(next(row for row in docs['prior']['windows'] if row['id']==name));raw=families.payload(next(row for row in docs['context']['windows'] if row['id']==name));m=families.payload(next(row for row in old['windows'] if row['id']==name))
        lc=m['accepted_cluster'] & ~b['source_protect'] & (raw['lake_id']==0) & np.isin(raw['cls'],(6,8,9,12)) & (b['upl_type_before_lone_clusters']==0)
        check(name+'_outside_active_exact',all(np.array_equal(v[~lc],a[k.replace('_before_lone_clusters','_before_islands_regions')][~lc]) for k,v in b.items() if k!='native_bbox'))
        check(name+'_registration',np.array_equal(a['native_bbox'],b['native_bbox']))
        check(name+'_fjord_precedence',np.array_equal(a['upl_type_before_islands_regions'][b['upl_type_before_lone_clusters']==1],b['upl_type_before_lone_clusters'][b['upl_type_before_lone_clusters']==1]))
        if not lc.any():continue
        c=families.payload(next(row for row in docs['lone_context']['windows'] if row['id']==name));n=families.payload(next(row for row in docs['noise']['windows'] if row['id']==name))['lonecluster'].astype(float);seed=families.payload(next(row for row in docs['starts']['windows'] if row['id']==name))['seed_noise'].astype(float)
        weight=np.clip((m['membership'].astype(float)-.06)/.14,0.,1.);weight=weight*weight*(3.-2.*weight)
        ref=raw['reference'].astype(float);rel=np.maximum(c['lone_summit_envelope_m'].astype(float)-ref,0.)
        expected=dict(u=weight*(.7+.3*n)+.3*m['membership'].astype(float)/old['eligible_membership_global_max'],k=3.*(1.+.15*n),
            acc_crit_km2=np.full(lc.shape,12.),d_mult=np.ones(lc.shape),z_start=ref+5.*seed,upl_type=np.full(lc.shape,2),
            upl_group=10000+m['candidate_component'],upl_mean=ref+weight*.25*rel,upl_peak=np.maximum(ref+weight*.45*rel,ref+30.),family=c['nearest_lone_family'])
        expected['ceiling']=expected['upl_peak']
        for key,value in expected.items():
            err=float(np.max(np.abs(value[lc].astype(float)-a[key+'_before_islands_regions'][lc].astype(float))))
            tol=.001 if key in ('z_start','upl_mean','upl_peak','ceiling') else 2e-6
            check(name+'_independent_'+key,err<=tol,max_abs=err,tolerance=tol)
        check(name+'_active_count_matches_context',int(lc.sum())==next(row for row in docs['lone_context']['windows'] if row['id']==name)['active_cells'])
    check('incomplete_state_explicit',docs['fields']['lone_cluster_pass_complete_for_windows'] and not docs['fields']['fresh_stage_c_complete'] and not docs['fields']['terrain_adopted'])
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,inputs=cfg['inputs'],complete_stage_c_verified=False,terrain_adopted=False))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(membership.__file__),Path(context.__file__),Path(families.__file__))))
