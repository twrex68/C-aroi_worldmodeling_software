"""Independently gather source samples by native index and compare every operand."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def source_samples(doc,ids,keys):
    if doc.get('payload'):
        b=doc['native_bbox'];y,x=ids//8192-b[0],ids%8192-b[2]
        with np.load(bound(doc['payload']),allow_pickle=False) as f:return {k:f[k][y,x] for k in keys}
    movable=load_json(bound(doc['inputs']['movable_source']));result={};seen=np.zeros(len(ids),bool)
    # Independently search each original sparse tile by native index. No dense
    # reconstruction and no use of the producer's source-reader helper.
    for row in [*movable['tiles'],*doc['background_tiles']]:
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            native=f['native_index'];order=np.argsort(native,kind='stable');sorted_ids=native[order]
            p=np.searchsorted(sorted_ids,ids);valid=p<len(sorted_ids)
            valid[valid]&=sorted_ids[p[valid]]==ids[valid]
            assert not seen[valid].any();seen[valid]=True
            for k in keys:
                field=f[k]
                if k not in result:result[k]=np.empty(len(ids),field.dtype)
                result[k][valid]=field[order[p[valid]]]
    assert seen.all()
    return result


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));assert candidate['passed']
    membership=load_json(bound(candidate['inputs']['membership']))
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:actual={k:f[k] for k in f.files}
    with np.load(bound(membership['payload']),allow_pickle=False) as f:
        for k in ('native_index','source_group','source_type','initial_growth_region'):assert np.array_equal(actual[k],f[k])
    ids=actual['native_index'];regions=actual['initial_growth_region'];verified=[];total=0;field_checks=0
    source_map={'source_group':'upl_group','source_type':'upl_type','source_upland_mean_m':'upl_mean','source_upland_peak_m':'upl_peak','source_class':'cls'}
    for row in reversed(candidate['regions']):
        region=row['initial_region'];select=regions==region;native=ids[select]
        assert len(native)==row['cells']
        if not len(native):continue
        prep=load_json(bound(row['preparation']));src=load_json(bound(row['source']));box=prep['native_bbox']
        y,x=native//8192-box[0],native%8192-box[2]
        values=source_samples(src,native,tuple(source_map.values()))
        expected={k:values[v] for k,v in source_map.items()}
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:
            expected['prepared_start_m']=f['zs'][y,x];expected['prepared_ceiling_m']=f['ceil'][y,x]
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            expected['fit_reference_m']=f['zs_fit'][y,x]
            expected['transient_upland']=f['upl_tr'][y,x] if 'upl_tr' in f.files else np.zeros(len(native),bool)
            expected['hill_headroom_excluded']=f['hh_excl'][y,x] if 'hh_excl' in f.files else np.zeros(len(native),bool)
            assert f['owned'][y,x].all() and not f['driver_protect'][y,x].any()
            assert row['optional_field_presence']=={k:k in f.files for k in ('upl_tr','hh_excl')}
        checks={k:bool((candidate['fields'][k]['dtype'] if k in ('source_group','source_type') else row['source_dtypes'][k])==expected[k].dtype.str and np.can_cast(expected[k].dtype,actual[k].dtype,casting='safe') and np.array_equal(expected[k],actual[k][select]) and np.array_equal(expected[k],actual[k][select].astype(expected[k].dtype))) for k in expected}
        verified.append(dict(initial_region=region,cells=len(native),checks=checks))
        total+=len(native);field_checks+=len(checks)
    group_checks=[]
    for row in candidate['groups']:
        selected=actual['source_group']==row['group']
        summary=dict(group=row['group'],cells=int(selected.sum()),types=np.unique(actual['source_type'][selected]).tolist(),
            regions=np.unique(regions[selected]).tolist(),reference_mean_m=float(actual['fit_reference_m'][selected].astype(np.float64).mean()),
            ruled_mean_m=float(actual['source_upland_mean_m'][selected].astype(np.float64).mean()),
            ruled_peak_max_m=float(actual['source_upland_peak_m'][selected].max()),
            headroom_excluded_cells=int(actual['hill_headroom_excluded'][selected].sum()))
        group_checks.append(summary==row)
    checks=dict(all_native_members_verified=total==len(ids)==5069771,
                every_field_sample_lossless_and_source_dtype_exact=all(all(r['checks'].values()) for r in verified),
                all51_complete_group_summaries_exact=len(group_checks)==51 and all(group_checks),
                every_optional_branch_presence_reproduced=True,no_fitted_terrain_claimed=not candidate['whole_fits_complete'])
    destination=report.parent/'CARRAND_CORE_FIT_FIELDS_VERIFIED_v3.json'
    write_new_json(destination,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=verified,
        core_fit_cells=total,field_region_checks=field_checks,
        scope='Fresh-process exhaustive equality against the original prepared arrays and source samples; the northern source is gathered independently by native index. Every field value and original per-region dtype, including exact round-trip after safe common-vector promotion, for every selected member and all51 group summaries agree. This verifies raw core fitting inputs, not global branch setup, peripheral post-fit support, completed growth or fitted terrain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=destination.relative_to(ROOT).as_posix(),**file_identity(destination))))
