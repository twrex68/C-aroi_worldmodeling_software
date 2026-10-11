"""Independent full-native donor search and regional-field equations."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import build_carrand_families_v1 as families
import carrand_source_context_v1 as context
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_regional_verified_v2.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(paths[k]) for k in ('fields','prior','context','regional_context','targets','starts','provinces','ruled')};checks=[]
    def check(n,v,**more):checks.append(dict(check=n,passed=bool(v),**more))
    donor=families.payload(docs['regional_context']['windows'][0]);win=docs['regional_context']['windows'][0];rc=donor['eligible_region'];yy,xx=np.nonzero(rc)
    queries=np.column_stack((yy+win['bbox'][0],xx+win['bbox'][2]));saved=np.column_stack((donor['nearest_lone_y'][rc],donor['nearest_lone_x'][rc]));parts=[]
    stream=context.Members({'cls':(paths['partition'],'cls')})
    for y in range(0,stream.shape[0],97):
        a=stream.rows(min(97,stream.shape[0]-y))['cls'];ry,rx=np.nonzero(a==5)
        if ry.size:parts.append(np.column_stack((ry+y,rx)))
    stream.close();pts=np.concatenate(parts).astype(float);del parts
    tree=cKDTree(pts);dist,index=tree.query(queries);sd=np.sqrt(((queries-saved)**2).sum(axis=1))
    check('full_native_nearest_lone_distance',np.array_equal(dist,sd),max_abs=float(abs(dist-sd).max()))
    check('saved_donors_are_native_lones',bool(np.all(tree.query(saved)[0]==0)))
    del pts,tree,index
    # A separate whole-native tree checks original ruled-range family donors.
    g=docs['provinces'];dy,dx=g['dy_km'],g['dx_km'];ruled={r['range_id']:r['family_code'] for r in docs['ruled']['ranges'] if r['sheet']=='lp'}
    lookup=np.zeros(max(ruled)+1,np.uint8)
    for k,v in ruled.items():lookup[k]=v
    stream=context.Members({'cls':(paths['partition'],'cls'),'owner':(paths['ranges'],'owner')});parts=[];codes=[]
    for y in range(0,stream.shape[0],97):
        a=stream.rows(min(97,stream.shape[0]-y));fm=lookup[np.minimum(a['owner'],len(lookup)-1)];have=(a['cls']==4)&(fm>0);ry,rx=np.nonzero(have)
        if ry.size:parts.append(np.column_stack(((ry+y)*dy,rx*dx)));codes.append(fm[have])
    stream.close();pts=np.concatenate(parts);fc=np.concatenate(codes);del parts,codes
    tree=cKDTree(pts);dist,index=tree.query(saved*np.array([dy,dx]));picked=fc[index];del tree,pts,fc,index
    with np.load(paths['district_data'],allow_pickle=False) as f:district=f['district']
    base=district[np.minimum(saved[:,0]//96,district.shape[0]-1),np.minimum(saved[:,1]//96,district.shape[1]-1)]
    mountain=families.source_api(paths['source'])['MOUNTAIN_FAMILY_CODES'];base=np.where(np.isin(base,mountain),base,1)
    expected=np.where(dist<=400.,picked,base);check('full_native_independent_donor_family',np.array_equal(expected,donor['nearest_lone_family'][rc]))
    for row in docs['fields']['windows']:
        name=row['id'];a=families.payload(row);b=families.payload(next(r for r in docs['prior']['windows'] if r['id']==name));raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));t=families.payload(next(r for r in docs['targets']['windows'] if r['id']==name))
        mask=(t['region_m']>.01)&(raw['lake_id']==0)&~b['source_protect']&np.isin(raw['cls'],(6,8,9,12))&np.isin(b['upl_type_before_islands_regions'],(0,2));active=a['upl_type_before_final_blend']>0
        for k,v in b.items():
            if k=='native_bbox':check(name+'_registration',np.array_equal(v,a[k]));continue
            dest=k.replace('_before_islands_regions','_before_final_blend');expected=v.copy()
            if dest=='lem_extra_before_final_blend':expected|=active
            if dest=='u_before_final_blend':expected[active]=np.maximum(expected[active],1e-4)
            check(name+'_outside_region_'+k,np.array_equal(expected[~mask],a[dest][~mask]))
        check(name+'_no_pass_cols',not a['pass_col'].any() and not (raw['cls']==7).any())
        if not mask.any():continue
        check(name+'_no_overlap_with_old_lone_clusters',not (b['upl_type_before_islands_regions'][mask]==2).any())
        seed=families.payload(next(r for r in docs['starts']['windows'] if r['id']==name))['seed_noise'].astype(float);start=raw['reference'].astype(float)+5.*seed
        peak=np.maximum.reduce((t['unblended_peak_m'].astype(float),t['unblended_mean_m'].astype(float)+1.,start+1.))
        values=dict(u=np.maximum(t['unblended_u_shape'],1e-4),k=t['unblended_k_mult'],acc_crit_km2=np.full(mask.shape,12.),d_mult=np.ones(mask.shape),z_start=start,
            upl_type=np.full(mask.shape,2),upl_group=40000+t['region_id'].astype(np.int32),upl_mean=t['unblended_mean_m'],upl_peak=peak,ceiling=peak,family=donor['nearest_lone_family'])
        for key,value in values.items():
            err=float(np.max(np.abs(value[mask].astype(float)-a[key+'_before_final_blend'][mask].astype(float))));tol=.001 if key in ('z_start','upl_mean','upl_peak','ceiling') else 2e-6
            check(name+'_independent_'+key,err<=tol,max_abs=err,tolerance=tol)
        check(name+'_enclosed_gaps_unchanged',not (mask&b['hole_enclosed']).any())
    check('no_false_complete_claim',not docs['fields']['fresh_stage_c_complete'] and not docs['fields']['terrain_adopted'])
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,inputs=cfg['inputs'],fresh_stage_c_complete=False,terrain_adopted=False))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),Path(context.__file__))))
