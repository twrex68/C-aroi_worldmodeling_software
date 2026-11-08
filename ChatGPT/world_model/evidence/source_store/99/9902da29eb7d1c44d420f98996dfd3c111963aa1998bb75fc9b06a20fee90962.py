"""Recover the pilot's immutable growth chain and verify native raw output."""
import json
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    pilot=load_json(bound(cfg['inputs']['pilot']))
    prep=load_json(bound(cfg['inputs']['pre_growth']))
    source=load_json(bound(cfg['inputs']['tile_context']))
    assert pilot['passed'] and prep['passed'] and source['passed']
    checkpoint=bound(pilot['checkpoint'])
    root=checkpoint.with_name(checkpoint.stem+'_part').with_suffix('.journal')
    assert pilot['journal_path']!=root.relative_to(ROOT).as_posix()
    assert root.name=='tile_0106_part.journal'
    first=load_json(root/'commit-000001.json')
    sys.path.insert(0,str(ROOT/'ChatGPT'))
    from world_model.checkpoint import CheckpointStore
    store=CheckpointStore(root,first['signature'],max_blob_bytes=8*1048576)
    commits=store.recover()
    with np.load(bound(prep['payload']),allow_pickle=False) as p, \
         np.load(bound(source['payload']),allow_pickle=False) as s:
        own=p['final_domain'].copy();start=p['z_start'].copy()
        assert np.array_equal(own,s['final_domain'])
        assert not s['saral_design_fixed'].any()
    assert int(own.sum())==4941
    previous=0;previous_hist=np.empty(0,np.float64);previous_records=[]
    max_balance=0.0;states=[]
    for commit in commits:
        with np.load(store.root/commit['blob']['path'],allow_pickle=False) as p:
            z=p['z64'].copy();done=int(p['done']);hist=p['hist'].copy()
            records=json.loads(str(p['records']));saved_sig=str(p['sig'])
            stopped=int(p['stopped'])
        assert saved_sig==store.signature and z.dtype==np.float64 and z.shape==own.shape
        assert 1<=done-previous<=25 and len(hist)==len(records)==done
        assert np.array_equal(hist[:previous],previous_hist)
        assert records[:previous]==previous_records
        assert np.isfinite(z).all() and np.array_equal(z[~own],start[~own].astype(np.float64))
        assert commit['state']['done']==done
        for row in records[previous:]:
            assert 0<=abs(row['balance_err'])<=.01
            max_balance=max(max_balance,abs(row['balance_err']))
        states.append(dict(sequence=commit['sequence'],done=done,
                           blob=commit['blob'],stopped=stopped))
        previous=done;previous_hist=hist;previous_records=records
    assert previous==pilot['meta']['steps']==271
    assert states[-1]['stopped']==271
    with np.load(bound(pilot['checkpoint']),allow_pickle=False) as p:
        native=p['z'].copy();meta=json.loads(str(p['meta']))
    assert np.array_equal(native,z.astype(np.float32)) and meta==pilot['meta']
    assert np.array_equal(native[~own],start[~own])
    control=report.parent/'CARRAND_FINAL_TILE106_GROWTH_VERIFIED_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                chain_signature=store.signature,
                                corrected_journal_path=root.relative_to(ROOT).as_posix(),
                                original_pilot_control_journal_path_error=pilot['journal_path'],
                                journal_commits=len(commits),completed_steps=previous,
                                checked_growth_cells=int(own.sum()),
                                maximum_absolute_balance_error=max_balance,
                                native_output_exact_to_last_float64_state=True,
                                held_cells_bit_exact=True,
                                all_journal_blobs_hash_checked=True,
                                states=states,
                                production_signature=False,
                                full_raw_complement_complete=False,
                                whole_fits_complete=False,
                                scope='Independent signed-journal and native-result verification of one original-driver growth pilot.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
