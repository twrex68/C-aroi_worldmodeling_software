"""Reconcile every screened simple type-3 owner with immutable growth evidence."""
from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

STAGES=('context','verified','growth','pilot','journal','numeric')
EXCEPTIONAL={14:'tile14',25:'tile25',138:'tile138'}


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    screen=load_json(bound(cfg['inputs']['screen']))
    census=load_json(bound(cfg['inputs']['owner_census']))
    label_fix=load_json(bound(cfg['inputs']['tile25_label_fix']))
    assert screen['passed'] and census['passed']
    assert label_fix['passed'] and label_fix['original_pilot_uses_identical_payload']
    assert label_fix['corrected_group']==25128
    ready=[r for r in screen['candidates'] if r['ready_for_generic_type3_preparation']]
    assert len(ready)==24 and sum(r['missing_cells'] for r in ready)==550263
    rows=[];seen=set()
    for row in ready:
        ti=row['tile_id'];cells=row['missing_cells']
        assert ti not in seen;seen.add(ti)
        owner=next(r for r in census['tiles'] if r['tile_id']==ti)
        assert owner['counts']['missing']==cells
        if ti in EXCEPTIONAL:
            check=load_json(bound(cfg['inputs'][EXCEPTIONAL[ti]+'_journal']))
            assert check['passed'] and check['checked_growth_cells']==cells
            assert check['all_journal_blobs_hash_checked'] and check['completed_steps']==300
            assert check['journal_commits']==12 and abs(check['maximum_absolute_balance_error'])<=.01
            assert (check.get('held_model_cells_bit_exact') or check.get('held_cells_bit_exact'))
            assert (check.get('native_output_exact_to_back_resampled_last_state') or
                    check.get('native_output_exact_to_last_float64_state'))
            if ti in (14,25):
                assert check['owner_only_native_stitch_exact']
                numeric=load_json(bound(cfg['inputs'][EXCEPTIONAL[ti]+'_numeric']))
                assert numeric['passed'] and numeric['numeric_input_digest']
                fingerprint=numeric['numeric_input_digest']
            else:fingerprint=None
            kind='earlier_independently_verified'
        else:
            stages={stage:load_json(bound(cfg['inputs'][f'tile{ti}_{stage}']))
                    for stage in STAGES}
            assert all(r['passed'] for r in stages.values())
            assert stages['context']['tile_id']==ti
            assert stages['context']['counts']['final_domain']==cells
            assert stages['verified']['source_fields_exact']==60
            assert stages['growth']['tile_id']==ti
            assert stages['pilot']['tile']==ti and stages['pilot']['meta']['own_px']==cells
            check=stages['journal']
            assert check['checked_growth_cells']==cells and check['completed_steps']==300
            assert check['all_journal_blobs_hash_checked'] and check['journal_commits']==12
            assert check['held_model_cells_bit_exact'] and check['owner_only_native_stitch_exact']
            assert check['native_output_exact_to_back_resampled_last_state']
            assert abs(check['maximum_absolute_balance_error'])<=.01
            numeric=stages['numeric']
            assert numeric['numeric_input_digest'] and not numeric['production_signature_certified']
            fingerprint=numeric['numeric_input_digest']
            kind='six_stage_generic'
        rows.append(dict(tile_id=ti,missing_cells=cells,kind=kind,
                         journal_commits=check['journal_commits'],
                         numerical_input_digest=fingerprint))
    assert len(rows)==24 and len(seen)==24
    assert sum(r['missing_cells'] for r in rows)==550263
    assert sum(r['missing_cells'] for r in rows if r['kind']=='six_stage_generic')==300801
    # Bind the three other completed owners, rather than trusting a subtotal.
    other_verified=0
    for ti,cells in ((106,4941),(32,27121),(28,22182)):
        previous=load_json(bound(cfg['inputs'][f'other_tile{ti}_journal']))
        assert previous['passed'] and previous['checked_growth_cells']==cells
        assert previous['all_journal_blobs_hash_checked']
        assert abs(previous['maximum_absolute_balance_error'])<=.01
        other_verified+=cells
    assert other_verified==54244
    control=report.parent/'CARRAND_TYPE3_SCREEN_COMPLETION_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],screened_owner_tiles=24,
                                screened_owner_cells=550263,six_stage_generic_tiles=21,
                                six_stage_generic_cells=300801,
                                earlier_screened_tiles=[14,25,138],
                                other_verified_missing_cells=other_verified,
                                total_independently_verified_missing_cells=550263+other_verified,
                                total_missing_growth_cells=census['missing_growth_cells'],
                                rows=rows,production_signature_complete=False,
                                full_raw_field_complete=False,whole_fits_complete=False,
                                hydrology_complete=False,
                                scope='Screened type-3 raw-growth reconciliation only; no production stitch or final terrain.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
