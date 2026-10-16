"""Independently gather all prepared columns and compare earlier fit operands."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def same(a,b):
    return a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a.view(np.uint8),b.view(np.uint8))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    ack=load_json(bound(cfg['inputs']['boundary_ack']))
    assert ack['controller_pid']==cfg['controller_pid'] and not ack['worker_active'] and ack['hold']==cfg['inputs']['boundary_hold']
    plan=load_json(bound(cfg['inputs']['plan']));candidate=load_json(bound(cfg['inputs']['candidate']))
    assert candidate['passed'] and candidate['prepared_height_columns_complete']
    assert candidate['inputs']['plan']==cfg['inputs']['plan'] and candidate['owned_cells']==plan['expected_owned_cells']
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:values={k:f[k] for k in f.files}
    ids=values['native_index'];assert np.all(np.diff(ids)>0) and len(ids)==7098556
    covered=np.zeros(len(ids),bool);rows=[];w=plan['native_shape'][1]
    candidate_rows={r['initial_region']:r for r in candidate['regions']}
    assert len(candidate_rows)==len(candidate['regions'])==126
    for row in plan['regions']:
        prep=load_json(bound(row['preparation']));assert prep['passed'] and prep['full_driver_prepared']
        b=row['native_bbox']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];y,x=np.where(own)
            expected=(y.astype(np.int64)+b[0])*w+x+b[2]
            pos=np.searchsorted(ids,expected)
            assert (pos<len(ids)).all() and np.array_equal(ids[pos],expected) and not covered[pos].any()
            protected=f['driver_protect'][own];assert not protected.any()
            present='zs_fit' in f.files
            if present:
                original=f['zs_fit'][own]
                assert np.isfinite(original).all()
                assert same(values['fit_reference_m'][pos],original.astype(np.float64))
                assert same(values['fit_reference_m'][pos].astype(original.dtype),original)
            else:
                assert np.isnan(values['fit_reference_m'][pos]).all()
            assert (values['fit_reference_present'][pos]==present).all()
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:
            start=f['zs'][own];ceil=f['ceil'][own]
            assert same(values['prepared_start_m'][pos],start)
            assert same(values['prepared_ceiling_m'][pos],ceil.astype(np.float64))
            assert same(values['prepared_ceiling_m'][pos].astype(ceil.dtype),ceil)
        assert (values['initial_growth_region'][pos]==row['initial_region']).all()
        saved=candidate_rows[row['initial_region']]
        assert saved['preparation']==row['preparation'] and saved['payloads']==prep['payloads']
        assert saved['owned_cells']==len(pos)==row['owned_cells'] and saved['fit_reference_present']==present
        covered[pos]=True
        rows.append(dict(initial_region=row['initial_region'],owned_cells=len(pos),passed=True,
            full_original_ownership_exact=True,all_present_height_bytes_exact=True,
            optional_reference_presence_exact=True,no_protected_ownership=True))
    assert covered.all()
    followers=load_json(bound(cfg['inputs']['followers']))
    prior_checks=[]
    for key in ('expanded_core_payload','payload'):
        with np.load(bound(followers[key]),allow_pickle=False) as f:
            old_ids=f['native_index'];pos=np.searchsorted(ids,old_ids)
            assert (pos<len(ids)).all() and np.array_equal(ids[pos],old_ids)
            assert values['fit_reference_present'][pos].all()
            for field in ('prepared_start_m','prepared_ceiling_m','fit_reference_m'):
                old=f[field];got=values[field][pos]
                assert np.can_cast(old.dtype,got.dtype,casting='safe')
                assert same(got,old.astype(got.dtype)) and same(got.astype(old.dtype),old)
            prior_checks.append(dict(payload=followers[key],cells=len(old_ids),height_columns_bit_exact=True))
    checks=dict(all126_regions_verified=len(rows)==126,complete_unique_ownership=bool(covered.all()),
        no_extra_or_missing_cells=True,original_region_identities_exact=True,protected_exclusion_exact=True,
        all_present_prepared_height_bytes_exact=True,original_dtypes_recoverable=True,
        absent_fit_reference_not_substituted=True,expanded55_group_operands_bit_exact=prior_checks[0]['cells']==5300166,
        all_follower_operands_bit_exact=prior_checks[1]['cells']==556183)
    dest=report.parent/'CARRAND_PREPARED_HEIGHT_COLUMNS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        payload=candidate['payload'],regions=rows,prior_operand_checks=prior_checks,
        owned_cells=len(ids),prepared_height_columns_verified=True,whole_fits_complete=False,
        scope='Fresh-process full-owned-cell comparison to original preparation payloads and bit-exact bridge to all55 core groups and556183 follower cells. No terrain fitting, unowned context proof or final terrain adoption.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
