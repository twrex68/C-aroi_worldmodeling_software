"""Retain observed unowned prepared heights and exhaustive overlap disagreements."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['height_plan']));inventory=load_json(bound(cfg['inputs']['component_inventory']))
    envelope=load_json(bound(cfg['inputs']['height_envelope']));proof=load_json(bound(cfg['inputs']['height_envelope_verified']))
    assert proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['height_envelope']
    h,w=plan['native_shape'];assert [h,w]==[7572,8192]
    with np.load(bound(envelope['payload']),allow_pickle=False) as f:required=np.unpackbits(f['packed_required_read_support'],axis=1,count=w,bitorder='little').astype(bool)
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:
        owners=f['owners'];covered=np.unpackbits(f['packed_source_covered'],axis=1,count=w,bitorder='little').astype(bool)
        held=np.unpackbits(f['packed_protected_in_every_covering_preparation'],axis=1,count=w,bitorder='little').astype(bool)
    target=required & (owners==0);ids=np.flatnonzero(target);n=len(ids)
    assert n==envelope['counts']['required_cells']-envelope['counts']['owned_required_cells']
    positions=np.full((h,w),-1,np.int32);positions.ravel()[ids]=np.arange(n,dtype=np.int32)
    values=dict(native_index=ids,observation_count=np.zeros(n,np.uint16),protected_observation_count=np.zeros(n,np.uint16),
        fit_present_count=np.zeros(n,np.uint16),first_provider_region=np.zeros(n,np.int16),first_protected=np.zeros(n,bool),
        observed_start_m=np.full(n,np.nan,np.float32),observed_ceiling_m=np.full(n,np.nan,np.float64),
        observed_fit_reference_m=np.full(n,np.nan,np.float64),first_fit_reference_present=np.zeros(n,bool),
        disagreement_bits=np.zeros(n,np.uint8))
    rows=[];maxima={k:0. for k in ('start','ceiling','fit_reference')}
    for row in plan['regions']:
        prep=load_json(bound(row['preparation']));assert prep['passed'] and prep['full_driver_prepared'] and prep['payloads']==row['payloads']
        b=row['native_bbox'];p=positions[b[0]:b[1],b[2]:b[3]];mask=p>=0;ix=p[mask]
        if not len(ix):rows.append(dict(initial_region=row['initial_region'],unowned_observations=0));continue
        first=values['observation_count'][ix]==0
        with np.load(bound(row['payloads']['secondary']),allow_pickle=False) as f:
            assert not f['owned'][mask].any();protect=f['driver_protect'][mask]
            present='zs_fit' in f.files;fit=f['zs_fit'][mask].astype(np.float64) if present else np.full(len(ix),np.nan)
            assert not present or np.isfinite(fit).all()
            fit_dtype=f['zs_fit'].dtype.str if present else None
        with np.load(bound(row['payloads']['primary']),allow_pickle=False) as f:
            start=f['zs'][mask];ceiling=f['ceil'][mask].astype(np.float64)
            assert start.dtype==np.float32 and np.isfinite(start).all() and not np.any(np.isnan(ceiling)|np.isneginf(ceiling))
            ceiling_dtype=f['ceil'].dtype.str
        values['first_provider_region'][ix[first]]=row['initial_region'];values['first_protected'][ix[first]]=protect[first]
        values['first_fit_reference_present'][ix[first]]=present
        differences={};localmax={}
        for key,field,a,bit in (('start','observed_start_m',start,1),('ceiling','observed_ceiling_m',ceiling,2),('fit_reference','observed_fit_reference_m',fit,4)):
            values[field][ix[first]]=a[first]
            same=(values[field][ix]==a)|(np.isnan(values[field][ix])&np.isnan(a))
            mismatch=(~first)&~same;values['disagreement_bits'][ix[mismatch]]|=bit;differences[key]=int(mismatch.sum())
            valid=mismatch&np.isfinite(values[field][ix])&np.isfinite(a)
            delta=float(np.max(np.abs(values[field][ix][valid].astype(float)-a[valid].astype(float)),initial=0.))
            localmax[key]=delta;maxima[key]=max(maxima[key],delta)
        mismatch=(~first)&(values['first_protected'][ix]!=protect);values['disagreement_bits'][ix[mismatch]]|=8
        presence=(~first)&(values['first_fit_reference_present'][ix]!=present);values['disagreement_bits'][ix[presence]]|=16
        values['observation_count'][ix]+=1;values['protected_observation_count'][ix]+=protect.astype(np.uint16)
        values['fit_present_count'][ix]+=int(present)
        rows.append(dict(initial_region=row['initial_region'],unowned_observations=len(ix),first_observations=int(first.sum()),
            protected_observations=int(protect.sum()),field_disagreements=differences,protection_disagreements=int(mismatch.sum()),
            presence_disagreements=int(presence.sum()),maximum_finite_height_difference_m=localmax,
            source_dtypes=dict(zs=start.dtype.str,ceil=ceiling_dtype,zs_fit=fit_dtype)))
    count=values['observation_count'];pc=values['protected_observation_count'];bits=values['disagreement_bits']
    observed=count>0;allheld=observed&(pc==count);allfree=observed&(pc==0);mixed=observed&~allheld&~allfree
    assert np.array_equal(observed,covered.ravel()[ids]) and np.array_equal(allheld,held.ravel()[ids]&observed)
    exact=observed&(bits==0)&(values['fit_present_count']==count)
    category=np.zeros(n,np.uint8)
    category[allheld&exact]=1;category[allfree&exact]=2;category[mixed]=3
    category[observed&~exact&~mixed]=4
    values['context_category']=category
    # Source/saddle context from pass19 is retained separately, not represented
    # as completed transient preparation or substituted into these heights.
    pass19=load_json(bound(cfg['inputs']['pass19_source']));b=pass19['native_bbox'];py,px=ids//w,ids%w
    inpass=(py>=b[0])&(py<b[1])&(px>=b[2])&(px<b[3])
    values['inside_pass19_source_context']=inpass
    counts=dict(required_unowned_cells=n,prepared_covered_cells=int(observed.sum()),uncovered_preparation_cells=int((~observed).sum()),
        all_held_exact_height_cells=int((category==1).sum()),all_movable_exact_height_cells=int((category==2).sum()),
        all_held_exact_start_cells=int((allheld&((bits&1)==0)).sum()),
        mixed_protection_cells=int((category==3).sum()),height_or_presence_conflict_cells=int((category==4).sum()),
        any_height_conflict_cells=int(((bits&7)!=0).sum()),any_start_conflict_cells=int(((bits&1)!=0).sum()),
        any_ceiling_conflict_cells=int(((bits&2)!=0).sum()),any_fit_reference_conflict_cells=int(((bits&4)!=0).sum()),
        any_protection_conflict_cells=int(((bits&8)!=0).sum()),any_presence_conflict_cells=int(((bits&16)!=0).sum()),
        inside_pass19_source_cells=int(inpass.sum()),uncovered_but_pass19_source_available_cells=int((inpass&~observed).sum()),
        total_prepared_observations=int(count.astype(np.int64).sum()),maximum_covering_preparations=int(count.max(initial=0)))
    payload=report.parent/'CARRAND_UNOWNED_HEIGHT_CONTEXT_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**values)
    checks=dict(all126_registered_preparations_inspected=len(rows)==126,no_registered_owner_exported=True,
        coverage_and_all_held_mask_match_prior_independent_inventory=True,exact_missing_values_explicit=True,
        every_overlap_compared=True,all_original_payloads_retained=True,output_within_limit=payload.stat().st_size<240*1048576)
    dest=report.parent/'CARRAND_UNOWNED_HEIGHT_CONTEXT_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,counts=counts,
        maximum_finite_height_difference_m=maxima,field_disagreement_bits={'start':1,'ceiling':2,'fit_reference':4,'protection':8,'fit_presence':16},
        category_codes={'uncovered':0,'all_held_identical_heights':1,'all_movable_identical_prepared_heights':2,'mixed_protection':3,'height_or_presence_conflict':4},
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        field_metadata={k:dict(dtype=v.dtype.str,cells=len(v)) for k,v in values.items()},
        independent_verified=False,unowned_evolved_heights_complete=False,complete_numeric_context=False,whole_fits_complete=False,terrain_changed=False,
        scope='Every required unowned coordinate retains first observed prepared heights, provider/count/presence metadata and all overlap conflict bits. Exact agreement is necessary for reuse, not proof that movable prepared starts are evolved heights. Uncovered values are explicit NaNs/zero observations. Pass19 source-only coverage remains separately marked. No terrain fitted and no new erosion admitted.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
