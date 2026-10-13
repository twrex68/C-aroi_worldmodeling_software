"""Assemble unchanged core fitting inputs for every complete prepared group."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def native_source(doc, box, keys):
    b=doc['native_bbox'];shape=(box[1]-box[0],box[3]-box[2])
    assert b[0]<=box[0]<box[1]<=b[1] and b[2]<=box[2]<box[3]<=b[3]
    if doc.get('payload'):
        sl=(slice(box[0]-b[0],box[1]-b[0]),slice(box[2]-b[2],box[3]-b[2]))
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            return {k:f[k][sl].copy() for k in keys}
    movable=load_json(bound(doc['inputs']['movable_source']))
    result={};seen=np.zeros(shape,bool)
    for row in [*movable['tiles'],*doc['background_tiles']]:
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            ids=f['native_index'];y,x=ids//8192-box[0],ids%8192-box[2]
            use=(y>=0)&(y<shape[0])&(x>=0)&(x<shape[1]);y,x=y[use],x[use]
            assert not seen[y,x].any();seen[y,x]=True
            for k in keys:
                values=f[k]
                if k not in result:result[k]=np.empty(shape,values.dtype)
                assert result[k].dtype==values.dtype
                result[k][y,x]=values[use]
    assert seen.all()
    return result


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert not ack['worker_active'] and ack['controller_pid']==cfg['controller_pid'] and ack['hold']==cfg['inputs']['boundary_hold']
    membership=load_json(bound(cfg['inputs']['membership']))
    verified=load_json(bound(cfg['inputs']['membership_verified']))
    assert membership['passed'] and verified['passed'] and verified['inputs']['candidate']==cfg['inputs']['membership']
    with np.load(bound(membership['payload']),allow_pickle=False) as f:
        ids=f['native_index'];groups=f['source_group'];types=f['source_type'];regions=f['initial_growth_region']
    assert len(ids)==5069771 and np.all(np.diff(ids)>0)
    output=dict(native_index=ids,source_group=groups,source_type=types,initial_growth_region=regions)
    seen=np.zeros(len(ids),bool);rows=[]
    source_keys=('upl_group','upl_type','upl_mean','upl_peak','cls')
    for row in membership['regions']:
        region=row['initial_region'];select=np.flatnonzero(regions==region)
        prep=load_json(bound(row['preparation']));source=load_json(bound(row['source']));box=prep['native_bbox']
        assert prep['passed'] and source['passed'] and prep['full_driver_prepared']
        if not len(select):
            rows.append(dict(initial_region=region,cells=0,preparation=row['preparation'],source=row['source'],no_selected_fit_members=True));continue
        y,x=ids[select]//8192-box[0],ids[select]%8192-box[2]
        src=native_source(source,box,source_keys)
        assert np.array_equal(src['upl_group'][y,x],groups[select]) and np.array_equal(src['upl_type'][y,x],types[select])
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:
            fields={'prepared_start_m':f['zs'][y,x],'prepared_ceiling_m':f['ceil'][y,x]}
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            assert f['owned'][y,x].all() and not f['driver_protect'][y,x].any()
            fields['fit_reference_m']=f['zs_fit'][y,x]
            availability={k:k in f.files for k in ('upl_tr','hh_excl')}
            fields['transient_upland']=f['upl_tr'][y,x] if availability['upl_tr'] else np.zeros(len(select),bool)
            # The driver's hh_excl[U] explicitly falls back to false when absent.
            fields['hill_headroom_excluded']=f['hh_excl'][y,x] if availability['hh_excl'] else np.zeros(len(select),bool)
        fields.update(source_upland_mean_m=src['upl_mean'][y,x],source_upland_peak_m=src['upl_peak'][y,x],source_class=src['cls'][y,x])
        for k,values in fields.items():
            if k not in output:output[k]=np.empty(len(ids),values.dtype)
            if output[k].dtype!=values.dtype:
                promoted=np.promote_types(output[k].dtype,values.dtype)
                assert np.can_cast(output[k].dtype,promoted,casting='safe') and np.can_cast(values.dtype,promoted,casting='safe')
                widened=np.empty(len(ids),promoted);widened[seen]=output[k][seen];output[k]=widened
            assert np.can_cast(values.dtype,output[k].dtype,casting='safe')
            assert np.array_equal(values.astype(output[k].dtype).astype(values.dtype),values)
            if k=='prepared_ceiling_m':assert not (np.isnan(values)|np.isneginf(values)).any()
            elif values.dtype.kind=='f':assert np.isfinite(values).all(),(k,region)
            output[k][select]=values
        assert not seen[select].any();seen[select]=True
        rows.append(dict(initial_region=region,cells=len(select),preparation=row['preparation'],source=row['source'],
                         native_bbox=box,optional_field_presence=availability,source_dtypes={k:v.dtype.str for k,v in fields.items()},
                         fit_reference_differs_from_prepared_start=int(np.count_nonzero(fields['fit_reference_m']!=fields['prepared_start_m']))))
    assert seen.all()
    # Preserve raw ruled fields; the future original fitting block applies its
    # fjord compensation, peak-margin rules and group reductions in order.
    uniform_transient=all(r.get('optional_field_presence',{}).get('upl_tr',True) for r in rows)
    assert uniform_transient,'Mixed transient presence requires global branch resolution before use'
    summaries=[]
    for group in np.unique(groups):
        use=groups==group
        summaries.append(dict(group=int(group),cells=int(use.sum()),types=np.unique(types[use]).tolist(),
            regions=np.unique(regions[use]).tolist(),reference_mean_m=float(output['fit_reference_m'][use].astype(np.float64).mean()),
            ruled_mean_m=float(output['source_upland_mean_m'][use].astype(np.float64).mean()),
            ruled_peak_max_m=float(output['source_upland_peak_m'][use].max()),
            headroom_excluded_cells=int(output['hill_headroom_excluded'][use].sum())))
    payload=report.parent/'CARRAND_CORE_FIT_FIELDS_v2.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,**output)
    checks=dict(all5069771_members_once=bool(seen.all()),all51_groups_complete=len(summaries)==51,
                all67_preparations_accounted=len(rows)==67,source_groups_types_exact=True,
                all_source_values_lossless_and_original_dtypes_recorded=True,all_selected_cells_owned_unprotected=True,
                transient_branch_present_in_every_contributing_preparation=uniform_transient,
                raw_targets_saved_without_new_compensation=True,within_output_budget=payload.stat().st_size<220*1048576)
    destination=report.parent/'CARRAND_CORE_FIT_FIELDS_v2.json'
    write_new_json(destination,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        fields={k:dict(dtype=v.dtype.str,cells=v.size) for k,v in output.items()},regions=rows,groups=summaries,
        core_fit_cells=len(ids),global_transient_branch_present=True,whole_fits_complete=False,
        scope='Exact unmodified core values, losslessly promoted to common vector dtypes with original per-region dtypes recorded, for51 complete prepared fitting groups: prepared start/ceiling, fitting reference, ruled mean/peak, class/type/group and transient/headroom flags. Zero optional exclusion matches the original explicit fallback; transient presence is preserved separately. These are inputs, not fitted terrain. Complete raw growth, global scalar branch setup, stamp contacts, plateau followers and remaining post-fit spatial operations still precede final fitting/assembly.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=destination.relative_to(ROOT).as_posix(),**file_identity(destination))))
