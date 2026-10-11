"""Independent finite-kernel checks of delivered pre-carry source interiors."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_source_cores_verified_v1.json'


def kernel(sigma):
    radius=int(4*sigma+.5);x=np.arange(-radius,radius+1);v=np.exp(-.5*(x/sigma)**2);return v/v.sum()


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    docs={k:load_json(p) for k,p in paths.items()};checks=[];g=docs['provinces'];dy,dx=g['dy_km'],g['dx_km'];px=(dy+dx)/2
    def check(n,v,**more):checks.append(dict(check=n,passed=bool(v),**more))
    for row in docs['fields']['windows']:
        name=row['id'];a=families.payload(row);prior=next(r for r in docs['prior']['windows'] if r['id']==name);b=families.payload(prior);raw=families.payload(next(r for r in docs['context']['windows'] if r['id']==name));guard=row['guard_native_cells'];sl=(slice(guard,-guard),slice(guard,-guard))
        core=raw['cls'][sl];stamp=np.isin(core,(4,5));blend=~b['source_protect']&~np.isin(raw['cls'],(4,5,6))&(b['upl_type_before_final_blend']==0)
        check(name+'_registration',np.array_equal(a['native_bbox'],row['bbox']) and row['bbox']==[prior['bbox'][0]+guard,prior['bbox'][1]-guard,prior['bbox'][2]+guard,prior['bbox'][3]-guard])
        kr=kernel(12/px)
        for key in ('acc_crit_km2','d_mult','k','z_start'):
            inp=b[key+'_before_final_blend'];blur=ndi.convolve1d(ndi.convolve1d(inp.astype(float),kr,axis=1,mode='reflect'),kr,axis=0,mode='reflect')
            expected=np.where(blend,blur,inp)[sl];dest='k_mult' if key=='k' else key
            mask=~stamp if key=='z_start' else np.ones(core.shape,bool);err=float(np.max(abs(expected[mask]-a[dest][mask])));tol=.001 if key=='z_start' else 2e-6
            check(name+'_independent_blend_'+key,err<=tol,max_abs=err,tolerance=tol)
        for src,dest in [('u','u_shape'),('family','family'),('upl_type','upl_type'),('upl_group','upl_group'),('upl_mean','upl_mean'),('upl_peak','upl_peak'),('lem_extra','lem_extra')]:
            check(name+'_unchanged_'+dest,np.array_equal(a[dest],b[src+'_before_final_blend'][sl]))
        for key,expected in [('protect',b['source_protect'][sl]),('glacial',b['glacial'][sl]),('outlets',np.isin(core,(0,1,2))),('legacy_lake_id',raw['lake_id'][sl]),('reference_m',raw['reference'][sl])]:check(name+'_source_'+key,np.array_equal(a[key],expected))
        check(name+'_null_canyon_and_zone',not any(a[k].any() for k in ('canyon_trunk','canyon_h','canyon_base','fjord_intensity','pass_col')))
        check(name+'_nonstamp_ceilings_exact',np.array_equal(a['ceiling'][~stamp],b['ceiling_before_final_blend'][sl][~stamp]))
        if stamp.any():
            r=next(r for r in docs['stamp_support']['windows'] if r['id']==name);support=families.payload(r);source=support['upland_source'];yy,xx=np.nonzero(source);tree=cKDTree(np.column_stack((yy*dy,xx*dx)))
            distance,(iy,ix)=ndi.distance_transform_edt(~source,sampling=(dy,dx),return_indices=True);rise=np.maximum(support['ceiling'].astype(float)-support['reference_m'].astype(float),0.)
            weight=kernel(5/px);radius=len(weight)//2;exact=[];nearest_checks=[]
            for cy,cx in np.argwhere(stamp):
                sy=cy+row['bbox'][0]-r['bbox'][0];sx=cx+row['bbox'][2]-r['bbox'][2];ys,xs=np.mgrid[sy-radius:sy+radius+1,sx-radius:sx+radius+1];kd,_=tree.query(np.column_stack((ys.ravel()*dy,xs.ravel()*dx)));nearest_checks.append(np.allclose(kd,distance[ys,xs].ravel(),atol=1e-10,rtol=0))
                sample=rise[iy[ys,xs],ix[ys,xs]];nom=float(np.sum(sample*np.outer(weight,weight))) if distance[sy,sx]<=10 else 0.
                old=float(b['ceiling_before_final_blend'][sl][cy,cx]);new=old if old>=8424 else min(old+nom,8424.);delta=new-old;start=min(float(b['z_start_before_final_blend'][sl][cy,cx])+delta,8424.)
                exact.append(max(abs(nom-float(a['stamp_base_nominal_rise_m'][cy,cx])),abs(new-float(a['ceiling'][cy,cx])),abs(start-float(a['z_start'][cy,cx])),abs(delta-float(a['stamp_base_applied_rise_m'][cy,cx]))))
            check(name+'_independent_nearest_tree',all(nearest_checks));check(name+'_independent_stamp_convolution',max(exact)<.001,max_abs=max(exact))
            check(name+'_lone_target_tracks_ceiling',np.array_equal(a['lone_target'][core==5],a['ceiling'][core==5]))
            dz=a['z_start'][stamp].astype(float)-b['z_start_before_final_blend'][sl][stamp].astype(float);dc=a['ceiling'][stamp].astype(float)-b['ceiling_before_final_blend'][sl][stamp].astype(float)
            check(name+'_same_base_and_summit_delta',np.max(abs(dz-dc))<.001,max_abs=float(np.max(abs(dz-dc))))
    check('contains_actual_stamp_repair',sum(r['risen_stamp_cells'] for r in docs['fields']['windows'])>0)
    check('explicit_pre_carry_scope',not docs['fields']['individual_source_carry_applied'] and not docs['fields']['fresh_stage_c_complete'] and not docs['fields']['terrain_adopted'])
    for k,p in paths.items():check('unchanged_'+k,file_identity(p)['sha256']==cfg['inputs'][k]['sha256'])
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,inputs=cfg['inputs'],fresh_stage_c_complete=False,terrain_adopted=False))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
