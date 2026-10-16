"""Independently reconstruct sparse unowned height observations by native indices."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def exact(a,b):return a.dtype==b.dtype and a.shape==b.shape and a.tobytes()==b.tobytes()


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));plan=load_json(bound(cfg['inputs']['height_plan']))
    inv=load_json(bound(cfg['inputs']['component_inventory']));env=load_json(bound(cfg['inputs']['height_envelope']))
    assert candidate['passed'] and candidate['inputs']['height_plan']==cfg['inputs']['height_plan']
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    ids=a['native_index'];n=len(ids);h,w=plan['native_shape'];assert np.all(np.diff(ids)>0)
    with np.load(bound(inv['payload']),allow_pickle=False) as f:
        owners=f['owners'];covered=f['packed_source_covered'];protected=f['packed_protected_in_every_covering_preparation']
    with np.load(bound(env['payload']),allow_pickle=False) as f:required=f['packed_required_read_support']
    expected=[]
    for y in range(0,h,128):
        r=np.unpackbits(required[y:y+128],axis=1,count=w,bitorder='little').astype(bool)
        expected.append(np.flatnonzero(r&(owners[y:y+128]==0))+y*w)
    assert np.array_equal(ids,np.concatenate(expected));del expected,required,owners
    count=np.zeros(n,np.uint16);held=np.zeros(n,np.uint16);presence=np.zeros(n,np.uint16);bits=np.zeros(n,np.uint8)
    first=np.zeros(n,np.int16);rows=[];maxima={k:0. for k in ('start','ceiling','fit_reference')}
    for row in plan['regions']:
        b=row['native_bbox'];lo,hi=np.searchsorted(ids,[b[0]*w,b[1]*w]);ix=np.arange(lo,hi)
        x=ids[ix]%w;ix=ix[(x>=b[2])&(x<b[3])]
        if not len(ix):rows.append(dict(initial_region=row['initial_region'],unowned_observations=0));continue
        y=ids[ix]//w-b[0];x=ids[ix]%w-b[2];fresh=count[ix]==0
        prep=load_json(bound(row['preparation']));assert prep['passed'] and prep['full_driver_prepared'] and prep['payloads']==row['payloads']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            assert not f['owned'][y,x].any();prot=f['driver_protect'][y,x]
            present='zs_fit' in f.files;fit=f['zs_fit'][y,x].astype(np.float64) if present else np.full(len(ix),np.nan)
            dtype=f['zs_fit'].dtype.str if present else None
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:
            start=f['zs'][y,x];ceil=f['ceil'][y,x].astype(np.float64);ceiltype=f['ceil'].dtype.str
        first[ix[fresh]]=row['initial_region'];assert np.array_equal(a['first_protected'][ix[fresh]],prot[fresh])
        assert (a['first_fit_reference_present'][ix[fresh]]==present).all()
        differences={};localmax={}
        for key,field,v,bit in (('start','observed_start_m',start,1),('ceiling','observed_ceiling_m',ceil,2),('fit_reference','observed_fit_reference_m',fit,4)):
            assert exact(a[field][ix[fresh]],v[fresh]),(row['initial_region'],field,'first_provider')
            mismatch=(~fresh)&~((a[field][ix]==v)|(np.isnan(a[field][ix])&np.isnan(v)))
            bits[ix[mismatch]]|=bit;differences[key]=int(mismatch.sum())
            ok=mismatch&np.isfinite(a[field][ix])&np.isfinite(v)
            delta=float(np.max(np.abs(a[field][ix][ok].astype(float)-v[ok].astype(float)),initial=0.))
            localmax[key]=delta;maxima[key]=max(maxima[key],delta)
        mixed=(~fresh)&(a['first_protected'][ix]!=prot);bits[ix[mixed]]|=8
        changed=(~fresh)&(a['first_fit_reference_present'][ix]!=present);bits[ix[changed]]|=16
        count[ix]+=1;held[ix]+=prot.astype(np.uint16);presence[ix]+=int(present)
        rows.append(dict(initial_region=row['initial_region'],unowned_observations=len(ix),first_observations=int(fresh.sum()),
            protected_observations=int(prot.sum()),field_disagreements=differences,protection_disagreements=int(mixed.sum()),
            presence_disagreements=int(changed.sum()),maximum_finite_height_difference_m=localmax,
            source_dtypes=dict(zs=start.dtype.str,ceil=ceiltype,zs_fit=dtype)))
    for key,v in (('observation_count',count),('protected_observation_count',held),('fit_present_count',presence),('first_provider_region',first),('disagreement_bits',bits)):
        assert exact(a[key],v),key
    assert rows==candidate['regions'] and maxima==candidate['maximum_finite_height_difference_m']
    observed=count>0;allheld=observed&(held==count);allfree=observed&(held==0);mixed=observed&~allheld&~allfree
    y=ids//w;x=ids%w
    oldcovered=((covered[y,x//8]>>(x%8))&1).astype(bool);oldheld=((protected[y,x//8]>>(x%8))&1).astype(bool)
    assert np.array_equal(observed,oldcovered) and np.array_equal(allheld,oldheld&observed)
    agree=observed&(bits==0)&(presence==count)
    category=np.select([~observed,mixed,allheld&agree,allfree&agree],[0,3,1,2],default=4).astype(np.uint8)
    assert exact(category,a['context_category'])
    absent=~observed
    assert all(np.isnan(a[k][absent]).all() for k in ('observed_start_m','observed_ceiling_m','observed_fit_reference_m'))
    assert not a['first_fit_reference_present'][absent].any() and not a['first_protected'][absent].any()
    doc=load_json(bound(cfg['inputs']['pass19_source']));b=doc['native_bbox'];inpass=(y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3])
    assert exact(inpass,a['inside_pass19_source_context'])
    counts=dict(required_unowned_cells=n,prepared_covered_cells=int(observed.sum()),uncovered_preparation_cells=int(absent.sum()),
        all_held_exact_height_cells=int((category==1).sum()),all_movable_exact_height_cells=int((category==2).sum()),
        all_held_exact_start_cells=int((allheld&((bits&1)==0)).sum()),mixed_protection_cells=int((category==3).sum()),
        height_or_presence_conflict_cells=int((category==4).sum()),any_height_conflict_cells=int(((bits&7)!=0).sum()),
        any_start_conflict_cells=int(((bits&1)!=0).sum()),any_ceiling_conflict_cells=int(((bits&2)!=0).sum()),
        any_fit_reference_conflict_cells=int(((bits&4)!=0).sum()),any_protection_conflict_cells=int(((bits&8)!=0).sum()),
        any_presence_conflict_cells=int(((bits&16)!=0).sum()),inside_pass19_source_cells=int(inpass.sum()),
        uncovered_but_pass19_source_available_cells=int((inpass&absent).sum()),total_prepared_observations=int(count.astype(np.int64).sum()),
        maximum_covering_preparations=int(count.max(initial=0)))
    assert counts==candidate['counts'] and sum(int((category==i).sum()) for i in range(5))==n
    assert all(a[k].dtype.str==v['dtype'] and len(a[k])==v['cells'] for k,v in candidate['field_metadata'].items())
    checks=dict(all_required_unowned_indices_exact=True,no_owned_terrain_in_context_vector=True,all126_preparations_replayed=True,
        every_original_first_provider_height_byte_exact=True,all_overlap_counts_and_conflicts_exact=True,
        all_missing_heights_explicit_not_substituted=True,existing_coverage_and_held_masks_exact=True,
        independent_native_index_lookup_exact=True,all_saved_dtypes_and_dimensions_exact=True,
        pass19_source_context_not_mislabelled_prepared=True,all_summary_counts_and_categories_exact=True,
        no_evolved_height_or_whole_fit_claim=not candidate['unowned_evolved_heights_complete'] and not candidate['whole_fits_complete'])
    dest=report.parent/'CARRAND_UNOWNED_HEIGHT_CONTEXT_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],counts=counts,
        maximum_finite_height_difference_m=maxima,payload=candidate['payload'],regional_observation_rows=len(rows),
        unowned_observed_heights_verified=True,unowned_evolved_heights_complete=False,complete_numeric_context=False,
        whole_fits_complete=False,terrain_changed=False,
        scope='Independent sparse global-index gather of every relevant value from126 original preparations; all first-observation bytes, repeated overlaps, dtypes, protection/presence, holes and categories verified. Held matching starts are retained candidates for original raw-context assembly; movable starts are not evolved heights. Other fitting fields, uncovered context and ordered numerical stage equivalence remain required.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
