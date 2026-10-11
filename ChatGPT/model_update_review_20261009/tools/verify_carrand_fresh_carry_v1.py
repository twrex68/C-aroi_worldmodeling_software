"""Independent native controls, nearest-support and source-equation checks."""
from pathlib import Path
import io
import numpy as np
from scipy.spatial import cKDTree
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json
import carrand_source_support_v2 as carry
import build_carrand_families_v1 as families
import prove_carrand_source_carry_v3 as statements
from world_model.checkpoint import CheckpointStore

PROFILE=PKG/'profiles/carrand_fresh_carry_verify_v1.json'


def bilinear(a, y, x):
    y=np.clip(y,0,a.shape[0]-1);x=np.clip(x,0,a.shape[1]-1)
    iy=y.astype(int);ix=x.astype(int);fy=y-iy;fx=x-ix
    j=np.minimum(iy+1,a.shape[0]-1);k=np.minimum(ix+1,a.shape[1]-1)
    return (1-fy)*((1-fx)*a[iy,ix]+fx*a[iy,k])+fy*((1-fx)*a[j,ix]+fx*a[j,k])


def worker(report):
    cfg=load_json(PROFILE);checks=[]
    def check(name,condition,**detail):checks.append(dict(check=name,passed=bool(condition),**detail))
    for v in cfg['inputs'].values():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']:raise ValueError('Changed bound input')
    rec=load_json(ROOT/cfg['inputs']['carry']['path']);inp=rec['inputs'];folder=(ROOT/cfg['inputs']['carry']['path']).parent
    for v in inp.values():
        if file_identity(ROOT/v['path'])['sha256']!=v['sha256']:raise ValueError('Changed producer input')
    receipt=load_json(ROOT/cfg['inputs']['receipt']['path'])
    check('bounded_completion',receipt['passed'] and receipt['accounting']['active_processes']==0)
    src=load_json(ROOT/inp['source']['path']);cal=load_json(ROOT/inp['calibration']['path']);controls=families.payload(cal)
    regional=families.payload(dict(payload=rec['regional_support']))
    control=load_json(ROOT/inp['control']['path']);q=control['parameters']['coarse_step_native_cells']
    with np.load(ROOT/inp['mask']['path'],allow_pickle=False) as a:water=a['water_feature_id']
    with np.load(ROOT/inp['scaffold']['path'],allow_pickle=False) as a:shores=a['native_shore_index'];floor_values=a['native_shore_minimum_m']
    idx=controls['native_plain_index'];values=controls['native_plain_datum_m'];codes=controls['native_plain_lake_code'];w=water.shape[1]
    points=np.column_stack((idx//w,idx%w));tree=cKDTree(points)
    coarse=regional['coarse_plain_datum_m']; control_coarse=bilinear(coarse,points[:,0]/q,points[:,1]/q).astype(np.float32)
    residuals=values-control_coarse
    for code,(old,new) in enumerate(zip(control['lakes'],cal['lakes']),1):
        expected=old['outer_regional_plain_datum_m']+(new['rise_scale']-1)*old['shape_amplitude_m']
        check(old['id']+'_outer_height',abs(regional['outer_levels_m'][code]-expected)<1e-9)
        use=(codes==code)&controls['genuine_plain_control']
        check(old['id']+'_mean_after_delivery',abs(values[use].astype(np.float32).mean(dtype=float)-new['required_plain_mean_m'])<.001)
    raised=np.load(ROOT/inp['raise_mask']['path'],mmap_mode='r',allow_pickle=False)
    journal=CheckpointStore(folder/'checkpoints',rec['checkpoint_signature'],max_blob_bytes=1024*1024,max_entries=8)
    entries=journal.recover();check('checkpoint_count',len(entries)==len(src['windows'])==5)
    candidates=load_json(ROOT/inp['candidates']['path']);paths={r['original']['path'].rsplit('/',1)[-1]:ROOT/r['candidate']['path'] for r in candidates['producers']}
    metrics=[]
    for win,entry in zip(rec['windows'],entries):
        name=win['id'];original=families.payload(next(r for r in src['windows'] if r['id']==name));out=families.payload(win)
        ya,yb,xa,xb=win['bbox'];shape=original['cls'].shape
        pack=carry.load_pack(ROOT/win['support_manifest']['path'],shape,(ya,xa))
        excluded={'cls','legacy_lake_id','reference_m','native_bbox','stamp_base_nominal_rise_m','stamp_base_applied_rise_m'}
        fields={k:v for k,v in original.items() if k not in excluded}
        yy,xx=np.meshgrid(np.arange(ya,yb)-1120,np.arange(xa,xb)-2100,indexing='ij')
        queries=np.column_stack((yy.ravel(),xx.ravel())); distance,nearest=tree.query(queries,workers=1)
        r=rec['parameters']['control_residual_radius_native_cells'];t=np.clip(1-distance/r,0,1);t=t*t*(3-2*t)
        coarse_samples=bilinear(coarse,queries[:,0]/q,queries[:,1]/q).astype(np.float32)
        target=coarse_samples+t*residuals[nearest]
        actual=pack['target_base_m'].ravel().astype(float);mismatch=np.flatnonzero(np.abs(target-actual)>.0002)
        # Equal-distance native-grid ties may choose different controls. Require
        # the actual value to match a genuinely nearest control's residual.
        bad=[]
        for j in mismatch:
            choices=tree.query_ball_point(queries[j],distance[j]+1e-9)
            choices=[i for i in choices if abs(np.linalg.norm(points[i]-queries[j])-distance[j])<1e-9]
            if not any(abs(actual[j]-(coarse_samples[j]+t[j]*residuals[i]))<.0002 for i in choices):bad.append(int(j))
        check(name+'_global_nearest_control_extension',not bad,alternate_nearest_ties=len(mismatch)-len(bad),failures=len(bad))
        exact=distance==0
        check(name+'_approved_controls_exact',np.array_equal(actual[exact].astype(np.float32),values[nearest[exact]].astype(np.float32)))
        # Direct spatial search against all raised cells in an independently
        # selected 34-cell neighbourhood; compare analytic smoothstep weights.
        a=max(0,ya-1150-34);b=min(raised.shape[0],yb-1150+34);c=max(0,xa-2088-34);d=min(raised.shape[1],xb-2088+34)
        ry,rx=np.nonzero(raised[a:b,c:d]);rq=np.column_stack((queries[:,0]+1120-1150,queries[:,1]+2100-2088))
        rd=cKDTree(np.column_stack((ry+a,rx+c))).query(rq,workers=1)[0] if len(ry) else np.full(len(rq),np.inf)
        rt=np.maximum(0,1-rd/rec['parameters']['outside_raise_native_cells']);expected_blend=(3*rt**2-2*rt**3).astype(np.float32).reshape(shape)
        check(name+'_raise_transition',np.max(np.abs(expected_blend-pack['blend_weight']))<1e-7)
        wet=water[ya-1120:yb-1120,xa-2100:xb-2100]
        check(name+'_individual_IDs',np.array_equal(out['carrand_water_feature_id'],wet) and np.array_equal(out['carrand_selected_water'],np.isin(wet,(1,2,3,4))))
        near=(shores//w>=ya-1120)&(shores//w<yb-1120)&(shores%w>=xa-2100)&(shores%w<xb-2100)
        expected_floor=np.full(shape,-np.inf,np.float32)
        expected_floor[shores[near]//w-(ya-1120),shores[near]%w-(xa-2100)]=floor_values[near]
        check(name+'_serialized_floor',np.array_equal(out['carrand_minimum_land_height_m'],expected_floor))
        active=pack['eligible_land'];feature=np.isin(original['cls'],(4,5,6))|(fields['upl_type']>0)|fields['lem_extra'];plain=active&(original['cls']==12)&~feature;fm=active&~plain
        expected=original['reference_m'].astype(float)+pack['blend_weight']*(pack['target_base_m']-original['reference_m'].astype(float))
        expected=np.maximum(expected,expected_floor)
        check(name+'_plain_datum',np.array_equal(out['carrand_plain_active'],plain) and np.max(np.abs(out['z_start'][plain]-expected[plain]),initial=0)<.0002)
        check(name+'_shore_floors',np.all(out['z_start']>=expected_floor-.002) and np.all(out['carrand_reference_m']>=expected_floor-.002))
        relief=True
        for key,domain in [('ceiling',np.isfinite(fields['ceiling'])),('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)]:
            selected=fm&domain
            relief &= np.max(np.abs((out[key][selected].astype(float)-out['z_start'][selected])-(fields[key][selected].astype(float)-fields['z_start'][selected])),initial=0)<.002
        check(name+'_feature_relief',relief)
        check(name+'_relative_fields_and_outside',all(np.array_equal(out[k],fields[k]) for k in ('u_shape','k_mult','d_mult','acc_crit_km2','upl_type','upl_group','protect','outlets','lem_extra')) and all(np.array_equal(out[k][~out['carrand_support_active']],v[~out['carrand_support_active']],equal_nan=True) for k,v in fields.items()))
        surface=np.zeros(shape,np.float32)
        for row in control['lakes']:surface[wet==row['code']]=row['lake_surface_m']
        selected=out['carrand_selected_water'];check(name+'_own_water_levels',np.array_equal(out['z_start'][selected],surface[selected]) and np.array_equal(out['carrand_reference_m'][selected],surface[selected]))
        env=dict(CARRAND=carry,F=out,sw=(slice(None),slice(None)),z_rec=original['reference_m'],np=np)
        statements.statement(paths['l3_mountain_lem_v43.py'],'CARRAND.reference_from_field',env)
        check(name+'_actual_D_read',np.array_equal(env['z_rec'],out['carrand_reference_m']))
        env=dict(np=np,from_v13=plain&~fields['protect'],z13=original['reference_m'],zE=out['z_start'],wfade=np.full(shape,.25),F=out,sw=(slice(None),slice(None)),CARRAND=carry)
        statements.statement(paths['l3_plains_stage_v9.py'],'CARRAND.plain_base_from_field',env)
        statements.statement(paths['l3_plains_stage_v9.py'],'np.where(from_v13,',env)
        env.update(z=env['zs'].copy(),protF=fields['protect']);statements.statement(paths['l3_plains_stage_v9.py'],'z[protF]',env)
        check(name+'_actual_F_plain_and_water',np.max(np.abs(env['z'][plain]-expected[plain]),initial=0)<.0002 and np.array_equal(env['z'][selected],surface[selected]))
        raw=(folder/'checkpoints'/entry['blob']['path']).read_bytes()
        check(name+'_checkpoint_exact',raw==(ROOT/win['payload']['path']).read_bytes() and entry['state']['native_bbox']==win['bbox'])
        untouched,empty=carry.rebase_stage_c(fields,original['reference_m'],original['cls'])
        check(name+'_null_path',untouched is fields and empty=={})
        metrics.append(dict(window=name,plain_cells=int(plain.sum()),feature_cells=int(fm.sum()),water_cells=int(selected.sum()),floor_cells=int(np.isfinite(expected_floor).sum())))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,metrics=metrics,scope='Fresh cores, source boundary equations and global nearest-control support verification. No full D evolution/fits or terrain acceptance.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(carry.__file__),Path(families.__file__),Path(statements.__file__))))
