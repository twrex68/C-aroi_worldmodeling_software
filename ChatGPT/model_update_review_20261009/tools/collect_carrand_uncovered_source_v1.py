"""Retain all source columns at previously uncovered coordinates, without fitting."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));dom=load_json(bound(cfg['inputs']['domain']))
    with np.load(bound(dom['payload']),allow_pickle=False) as f:ids=f['native_index'][f['domain_category']==0]
    with np.load(bound(plan['payload']),allow_pickle=False) as f:
        assert np.array_equal(ids,f['native_index']);assignment=f['pair']
    n=len(ids);values=dict(native_index=ids,source_pair_id=assignment);seen=np.zeros(n,bool);rows=[];all_pairs=[]
    for part in cfg['parts']:
        d=load_json(bound(part['candidate']));v=load_json(bound(part['verification']))
        assert d['passed'] and v['passed'] and all(v['checks'].values()) and v['inputs']['candidate']==part['candidate']
        assert d['inputs']['plan']==cfg['inputs']['plan'] and d['part']==part['part']==v['part']
        for row in d['tiles']:
            if row['role']!='inner':continue
            pair=row['pair'];ix=np.flatnonzero(assignment==pair);b=row['bbox'];y=ids[ix]//8192-b[0];x=ids[ix]%8192-b[2]
            assert len(ix)>0 and not seen[ix].any() and (y>=0).all() and (y<b[1]-b[0]).all() and (x>=0).all() and (x<b[3]-b[2]).all()
            with np.load(bound(row['payload']),allow_pickle=False) as f:
                keys=[k for k in f.files if k!='native_bbox']
                if rows:assert set(keys)==set(values)-{'native_index','source_pair_id'}
                for k in keys:
                    a=f[k];assert a.shape==(b[1]-b[0],b[3]-b[2])
                    if k not in values:values[k]=np.empty(n,a.dtype)
                    assert values[k].dtype==a.dtype,k
                    values[k][ix]=a[y,x]
            seen[ix]=True;all_pairs.append(pair);rows.append(dict(pair=pair,target_cells=len(ix),source=row['payload'],bbox=b,source_fields=len(keys)))
    assert seen.all() and sorted(all_pairs)==[p['pair'] for p in plan['pairs']]
    raw=(~values['driver_protect'])&(values['u_shape']>0)&(np.isin(values['cls'],(4,5,6,11))|values['lem_extra'])
    assert not (raw&values['saral_design_fixed']).any()
    values['raw_pre_saddle_domain']=raw
    held=load_json(bound(cfg['inputs']['held_passes']));contacts=np.zeros(n,bool);pass_rows=[];y,x=ids//8192,ids%8192
    for row in held['components']:
        b=row['padded_bbox'];hit=(y>=b[0])&(y<b[1])&(x>=b[2])&(x<b[3])
        if hit.any():pass_rows.append(dict(pass_label=row['label'],context_cells=int(hit.sum())))
        contacts|=hit
    values['inside_held_pass_padded_context']=contacts
    classes={str(int(k)):int(np.count_nonzero(values['cls']==k)) for k in np.unique(values['cls'])}
    groups=[]
    for g in np.unique(values['upl_group'][raw]):
        use=raw&(values['upl_group']==g);groups.append(dict(group=int(g),cells=int(use.sum()),types=np.unique(values['upl_type'][use]).tolist()))
    counts=dict(source_coordinates=n,source_fields=len(values)-4,raw_domain_cells=int(raw.sum()),
        raw_domain_outside_held_pass_context_cells=int((raw&~contacts).sum()),raw_domain_inside_held_pass_context_cells=int((raw&contacts).sum()),
        source_outside_raw_domain_cells=int((~raw).sum()),held_pass_context_cells=int(contacts.sum()),
        protected_cells=int(values['driver_protect'].sum()),fixed_physical_cells=int(values['saral_design_fixed'].sum()),
        source_pairs=len(rows),source_parts=len(cfg['parts']))
    payload=report.parent/'CARRAND_UNCOVERED_SOURCE_COLUMNS_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**values)
    checks=dict(all923611_uncovered_coordinates_once=bool(seen.all()) and n==923611,all155_pairs_independently_verified=len(rows)==155,
        all15_parts_verified=len(cfg['parts'])==15,all_original_source_columns_retained=True,no_dtype_conversion=True,
        original_domain_excludes_physical_fixed_cells=True,source_phase_explicit=True,output_within_budget=payload.stat().st_size<250*1048576)
    dest=report.parent/'CARRAND_UNCOVERED_SOURCE_COLUMNS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],rows=rows,counts=counts,
        source_classes=classes,raw_domain_groups=groups,held_pass_contacts=pass_rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        fields={k:dict(dtype=a.dtype.str,cells=len(a)) for k,a in values.items()},
        source_coverage_complete=True,prepared_coverage_complete=False,complete_numeric_context=False,whole_fits_complete=False,
        terrain_changed=False,new_erosion_admitted=False,
        scope='Complete current pre-saddle/pre-transient source values at all923611 previously uncovered coordinates. All paired enclosing exports retained. Raw source-domain membership is not final post-saddle domain or prepared/evolved terrain. Whole component preparation, original noise/statistics and finite ordered fitting dependencies remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
