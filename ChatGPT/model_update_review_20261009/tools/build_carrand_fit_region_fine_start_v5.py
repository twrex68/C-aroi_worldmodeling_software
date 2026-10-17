"""Original full-tile fine resampling and conservative return-grid floor proof."""
import hashlib
import io
import sys
import saral_driver_controls_v2 as SARAL
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_fit_region_native_source_v2 import source_fields


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    prep=load_json(bound(cfg['inputs']['preparation']));assert prep['passed'] and prep['full_driver_prepared']
    geo=load_json(bound(cfg['inputs']['geometry']));assert geo['passed']
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as p:zs_t=p['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as p:own=p['owned'];ot=p['driver_outlets']
    box=prep['native_bbox'];assert box==geo['bbox'] and geo['fiso']>=1.25
    src=source_fields(cfg,prep,('cls','carrand_minimum_land_height_m','island','wet','saved_own','saral_native_inner_bank','saral_native_land_target_m'))
    assert np.array_equal(own,src['saved_own'])
    cls=src['cls'];native_floor=src['carrand_minimum_land_height_m'];island=src['island'];wet=src['wet']
    inner=src['saral_native_inner_bank'];native_bank_target=src['saral_native_land_target_m']
    dry_control=dict(fixed=wet|island|inner,wet=wet)
    del src
    Ht,Wt=own.shape;Hc=max(8,int(round(Ht*geo['fiso'])));fy=Hc/Ht
    yc=(np.arange(Hc)+.5)/fy-.5;r0=np.clip(np.floor(yc).astype(int),0,Ht-1);r1=np.clip(r0+1,0,Ht-1);wr=np.clip(yc-r0,0,1)[:,None];rnn=np.clip(np.rint(yc).astype(int),0,Ht-1)
    # Actual D47 tile boundary rule, after original connected-group selection.
    ot=ot.copy();ot[0,:]=ot[-1,:]=ot[:,0]=ot[:,-1]=True;ot&=~own|np.isin(cls,(0,1,2))
    ot=SARAL.keep_dry_outlets(ot,dry_control)
    own_c=own[rnn];outlets=ot[rnn].copy();outlets[0,:]=outlets[-1,:]=outlets[:,0]=outlets[:,-1]=True;outlets&=~own_c|np.isin(cls[rnn],(0,1,2))
    outlets=SARAL.keep_dry_outlets(outlets,dry_control,rows=rnn)
    b=zs_t.astype(np.float64);z=np.where(own_c,b[r0]*(1-wr)+b[r1]*wr,zs_t[rnn]).astype(np.float32);del b
    yn=(np.arange(Ht)+.5)*fy-.5;q0=np.clip(np.floor(yn).astype(int),0,Hc-1);q1=np.clip(q0+1,0,Hc-1);vq=np.clip(yn-q0,0,1)
    zb=ndimage.gaussian_filter1d(z.astype(np.float64),.5*fy,axis=0,mode='nearest')
    back=zb[q0]*(1-vq[:,None])+zb[q1]*vq[:,None];del zb
    fy_idx,fx_idx=np.where(own&np.isfinite(native_floor));target=native_floor[fy_idx,fx_idx].astype(np.float64)
    original_margin=back[fy_idx,fx_idx]-target
    repair=original_margin<0
    margin=original_margin.copy();margin[repair]=zs_t[fy_idx[repair],fx_idx[repair]].astype(np.float64)-target[repair]
    del back
    sigma=.5*fy;radius=int(4*sigma+.5);offs=np.arange(-radius,radius+1);kernel=np.exp(-.5/sigma**2*offs**2);kernel/=kernel.sum()
    floor=np.full(z.shape,-np.inf,np.float64);constraints=[]
    for n,(y,x) in enumerate(zip(fy_idx,fx_idx)):
        # Positive weights of the actual Gaussian + linear return operator.
        ids=np.concatenate((np.clip(q0[y]+offs,0,Hc-1),np.clip(q1[y]+offs,0,Hc-1)))
        weights=np.concatenate((kernel*(1-vq[y]),kernel*vq[y]));rows,inv=np.unique(ids,return_inverse=True);w=np.zeros(rows.size);np.add.at(w,inv,weights)
        movable=own_c[rows,x];mass=float(w[movable].sum());assert mass>0
        reserve=.01  # metres; covers the final native float32 rounding only
        allowed=max(0.,margin[n]-reserve)/mass
        proposed=z[rows[movable],x].astype(np.float64)-allowed
        floor[rows[movable],x]=np.maximum(floor[rows[movable],x],proposed)
        constraints.append((int(y),int(x),rows,w,movable))
    finite=np.isfinite(floor);rounded=floor[finite].astype(np.float32);low=rounded.astype(np.float64)<floor[finite]
    rounded[low]=np.nextafter(rounded[low],np.float32(np.inf));floor[finite]=rounded.astype(np.float64)
    worst=[];formula_error=[]
    for n,(y,x,rows,w,movable) in enumerate(constraints):
        values=np.where(movable,floor[rows,x],z[rows,x])
        worst.append(float(zs_t[y,x])+float(np.sum(w*(values-z[rows,x]))) -target[n] if repair[n] else float(np.sum(w*values))-target[n])
        formula_error.append(abs(float(np.sum(w*z[rows,x]))-(original_margin[n]+target[n])))
    checks=dict(full_expected_model_shape=list(z.shape)==geo['model_shape'],original_native_membership_unchanged=int(own.sum())==prep['owned_cells'],
        fixed_model_cells_exact=np.array_equal(z[~own_c],zs_t[rnn][~own_c]),islands_not_outlets=not bool(outlets[island[rnn]].any()),
        water_held_and_outlet=bool((~own_c[wet[rnn]]).all() and outlets[wet[rnn]].all()),
        localized_reference_satisfies_all_native_floors=not len(margin) or bool(np.min(margin)>=0),model_floor_not_above_start=bool(np.all(floor<=z)),
        all_return_floor_constraints_proven=not len(worst) or bool(np.min(worst)>=-1e-9),return_weights_match_original_operator=not len(formula_error) or bool(np.max(formula_error)<1e-8),
        only_owned_model_cells_have_bounds=not bool((np.isfinite(floor)&~own_c).any()))
    checks['native_inner_banks_not_outlets']=not bool(ot[inner].any())
    checks['model_inner_banks_not_outlets']=not bool(outlets[inner[rnn]].any())
    checks['model_inner_banks_held']=not bool(own_c[inner[rnn]].any())
    checks['inner_bank_heights_equal_approved_native_cast']=np.array_equal(z[inner[rnn]],native_bank_target[rnn][inner[rnn]].astype(z.dtype))
    checks['native_constraint_count_matches_preparation']=len(target)==prep['movable_floor_cells']
    checks['empty_native_constraints_create_no_artificial_bounds']=bool(len(target) or not np.isfinite(floor).any())
    # Full registered fine geometry, fingerprinted as reproducible transient.
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',7572,8192);g=nt.geom_grid(yc+box[0],np.arange(box[2],box[3],dtype=np.float64))
    geom={k:np.ascontiguousarray(v/fy if k in ('gyy','gxy','area_km2') else v) for k,v in g.items()};del g
    fingerprints={}
    for k,v in geom.items():
        fingerprints[k]=dict(shape=list(v.shape),dtype=v.dtype.str,bytes=v.nbytes,sha256=hashlib.sha256(memoryview(v).cast('B')).hexdigest())
    checks['full_geometry_finite_and_positive_area']=all(np.isfinite(v).all() for v in geom.values()) and bool((geom['area_km2']>0).all())
    del geom
    payload=report.parent/'CARRAND_FIT_REGION_FINE_START_v5.npz'
    out=dict(z_start=z,packed_owned=np.packbits(own_c,axis=1,bitorder='little'),packed_outlets=np.packbits(outlets,axis=1,bitorder='little'),
        floor_index=np.flatnonzero(np.isfinite(floor)),floor_m=floor[np.isfinite(floor)],native_floor_y=fy_idx,native_floor_x=fx_idx,native_floor_m=target,
        repair_native_y=fy_idx[repair],repair_native_x=fx_idx[repair],repair_native_start_m=zs_t[fy_idx[repair],fx_idx[repair]],original_native_floor_margin_m=original_margin,
        native_bbox=np.array(box),model_shape=np.array(z.shape),rnn=rnn,r0=r0,r1=r1,wr=wr,q0=q0,q1=q1,vq=vq,
        packed_inner_banks=np.packbits(inner[rnn],axis=1,bitorder='little'),native_inner_bank_index=np.flatnonzero(inner),native_inner_bank_target_m=native_bank_target[inner])
    stream=io.BytesIO();np.savez_compressed(stream,**out);checks['payload_below_output_ceiling']=stream.tell()<124*1048576
    if checks['payload_below_output_ceiling']:
        with payload.open('xb') as f:f.write(stream.getbuffer())
    doc=report.parent/'CARRAND_FIT_REGION_FINE_START_v5.json';checks={k:bool(v) for k,v in checks.items()}
    write_new_json(doc,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],model_shape=list(z.shape),model_cells=z.size,model_owned_cells=int(own_c.sum()),
        native_bbox=box,native_shape=list(own.shape),initial_region=prep['initial_region'],fiso=geo['fiso'],fy=fy,model_floor_cells=int(np.isfinite(floor).sum()),native_floor_cells=len(target),
        initial_native_floor_margin_min_m=float(np.min(original_margin)) if len(original_margin) else None,
        localized_reference_margin_min_m=float(np.min(margin)) if len(margin) else None,localized_return_repair_cells=int(repair.sum()),localized_return_required=bool(repair.any()),production_admitted=False,return_floor_margin_min_m=float(np.min(worst)) if len(worst) else None,maximum_weighted_return_error_m=float(np.max(formula_error)) if len(formula_error) else None,
        floor_constraints_applicable=bool(len(target)),
        model_floor_above_start_cells=int((floor>z).sum()),geometry=fingerprints,
        native_inner_bank_cells=int(inner.sum()),model_inner_bank_cells=int(inner[rnn].sum()),
        native_inner_bank_outlets=int(ot[inner].sum()),model_inner_bank_outlets=int(outlets[inner[rnn]].sum()),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)) if payload.exists() else None,
        full_resampling_verified=False,terrain_grown=False,
        scope='Original model start, ownership, outlets and geometry unchanged. Localized return controls rebase only infeasible zero-step native shore constraints onto their native start; other native cells use original return. Positive-weight floor bounds round upward to float32 and are enforced before erosion. Candidate inputs only; dedicated return/rounding verification and all parameter checks required before production.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
