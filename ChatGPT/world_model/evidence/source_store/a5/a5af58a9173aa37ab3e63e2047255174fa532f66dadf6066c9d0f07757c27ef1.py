"""Recover signed type-3 owner growth and check exact native owner output."""
import json
import sys
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    pilot=load_json(bound(cfg['inputs']['pilot']))
    prep=load_json(bound(cfg['inputs']['pre_growth']))
    ti=int(cfg['selection']['tile_id'])
    preflight=load_json(bound(cfg['inputs']['resource_preflight']))
    assert pilot['passed'] and prep['passed'] and preflight['passed'] and pilot['tile']==ti
    row=next(r for r in preflight['tiles'] if r['tile_id']==ti)
    assert row['branch'] in ('native','rows_up')
    checkpoint=bound(pilot['checkpoint'])
    root=ROOT/pilot['journal_path']
    assert root==checkpoint.with_name(checkpoint.stem+'_part').with_suffix('.journal')
    assert root.name==f'tile_{ti:04d}_part.journal'
    first=load_json(root/'commit-000001.json')
    sys.path.insert(0,str(ROOT/'ChatGPT'))
    from world_model.checkpoint import CheckpointStore
    store=CheckpointStore(root,first['signature'],max_blob_bytes=8*1048576)
    commits=store.recover()
    with np.load(bound(prep['payload']),allow_pickle=False) as p:
        own=p['final_domain'].copy();start=p['z_start'].copy()
    assert list(own.shape)==row['native_shape'] and int(own.sum())==pilot['meta']['own_px']
    Ht,Wt=own.shape;Hc=row['model_shape'][0];fy=Hc/Ht
    if row['branch']=='rows_up':
        yc=(np.arange(Hc)+0.5)/fy-0.5
        r0=np.clip(np.floor(yc).astype(int),0,Ht-1)
        r1=np.clip(r0+1,0,Ht-1)
        wr=np.clip(yc-r0,0,1)[:,None]
        nearest=np.clip(np.rint(yc).astype(int),0,Ht-1)
        owner_model=own[nearest]
        up=start.astype(np.float64)[r0]*(1-wr)+start.astype(np.float64)[r1]*wr
        held_model=np.where(owner_model,up,start[nearest]).astype(np.float32).astype(np.float64)
    else:
        assert Hc==Ht
        owner_model=own
        held_model=start.astype(np.float64)
    previous=0;previous_hist=np.empty(0,np.float64);previous_records=[]
    max_balance=0.0;states=[]
    for commit in commits:
        with np.load(store.root/commit['blob']['path'],allow_pickle=False) as p:
            z=p['z64'].copy();done=int(p['done']);hist=p['hist'].copy()
            records=json.loads(str(p['records']));saved_sig=str(p['sig'])
            stopped=int(p['stopped'])
        assert saved_sig==store.signature and z.dtype==np.float64 and z.shape==(Hc,Wt)
        assert 1<=done-previous<=25 and len(hist)==len(records)==done
        assert np.array_equal(hist[:previous],previous_hist)
        assert records[:previous]==previous_records
        assert np.isfinite(z).all() and np.array_equal(z[~owner_model],held_model[~owner_model])
        assert commit['state']['done']==done
        for record in records[previous:]:
            assert 0<=abs(record['balance_err'])<=.01
            max_balance=max(max_balance,abs(record['balance_err']))
        states.append(dict(sequence=commit['sequence'],done=done,
                           blob=commit['blob'],stopped=stopped))
        previous=done;previous_hist=hist;previous_records=records
    assert previous==pilot['meta']['steps']==300
    assert states[-1]['stopped']==-1 and pilot['meta']['no_stop']
    # SARAL_STATE.grow returns float32; its immutable journal stores float64.
    delivered=z.astype(np.float32)
    if row['branch']=='rows_up':
        yn=(np.arange(Ht)+0.5)*fy-0.5
        q0=np.clip(np.floor(yn).astype(int),0,Hc-1)
        q1=np.clip(q0+1,0,Hc-1)
        vq=np.clip(yn-q0,0,1)[:,None]
        smoothed=ndimage.gaussian_filter1d(delivered.astype(np.float64),0.5*fy,axis=0,mode='nearest')
        reconstructed=(smoothed[q0]*(1-vq)+smoothed[q1]*vq).astype(np.float32)
    else:
        reconstructed=delivered
    with np.load(bound(pilot['checkpoint']),allow_pickle=False) as p:
        native=p['z'].copy();meta=json.loads(str(p['meta']))
    assert np.array_equal(native,reconstructed) and meta==pilot['meta']
    stitched=np.where(own,native,start)
    assert np.array_equal(stitched[~own],start[~own])
    assert np.array_equal(stitched[own],native[own])
    control=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_GROWTH_VERIFIED_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                chain_signature=store.signature,
                                journal_path=root.relative_to(ROOT).as_posix(),
                                journal_commits=len(commits),completed_steps=previous,
                                checked_growth_cells=int(own.sum()),
                                maximum_absolute_balance_error=max_balance,
                                model_branch=row['branch'],model_shape=[Hc,Wt],
                                native_output_exact_to_back_resampled_last_state=True,
                                held_model_cells_bit_exact=True,
                                owner_only_native_stitch_exact=True,
                                all_journal_blobs_hash_checked=True,states=states,
                                production_signature=False,
                                full_raw_complement_complete=False,whole_fits_complete=False,
                                scope='Independent signed-journal, held-model and native-output verification of one original-driver type-3 owner.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))

