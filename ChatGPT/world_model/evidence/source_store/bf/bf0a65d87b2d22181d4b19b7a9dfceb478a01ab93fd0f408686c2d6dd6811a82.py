"""Assemble a partial sparse raw-height overlay from verified type-3 owners."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from certify_carrand_type3_owner_numeric_inputs_v1 import fingerprint

H,W=7572,8192


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    screen=load_json(bound(cfg['inputs']['screen']))
    raw=load_json(bound(cfg['inputs']['old_sparse_raw']))
    completion=load_json(bound(cfg['inputs']['completion']))
    label_fix=load_json(bound(cfg['inputs']['tile25_label_fix']))
    assert screen['passed'] and raw['passed'] and completion['passed'] and label_fix['passed']
    assert completion['screened_owner_cells']==550263
    assert label_fix['original_pilot_uses_identical_payload']
    ready=[r for r in screen['candidates'] if r['ready_for_generic_type3_preparation']]
    assert len(ready)==24 and sum(r['missing_cells'] for r in ready)==550263
    with np.load(bound(raw['payload']),allow_pickle=False) as f:
        prior=f['native_index'].copy()
    assert np.all(prior[:-1]<prior[1:])
    indices=[];heights=[];identities=[];rows=[]
    for item in ready:
        ti=item['tile_id'];cells=item['missing_cells']
        prep=load_json(bound(cfg['inputs'][f'tile{ti}_pre_growth']))
        pilot=load_json(bound(cfg['inputs'][f'tile{ti}_pilot']))
        verified=load_json(bound(cfg['inputs'][f'tile{ti}_journal']))
        numeric=load_json(bound(cfg['inputs'][f'tile{ti}_numeric']))
        assert all(r['passed'] for r in (prep,pilot,verified,numeric))
        assert verified['checked_growth_cells']==cells
        assert verified['all_journal_blobs_hash_checked']
        assert numeric['numeric_input_digest'] and not numeric['production_signature_certified']
        assert pilot['checkpoint']['sha256']==file_identity(bound(pilot['checkpoint']))['sha256']
        with np.load(bound(prep['payload']),allow_pickle=False) as p, \
             np.load(bound(pilot['checkpoint']),allow_pickle=False) as c:
            box=p['native_bbox'].tolist()
            assert box==item['bbox']==c['bbox'].tolist()
            owner=p['final_domain'].copy()
            z=c['z'].copy()
            assert owner.shape==z.shape and int(owner.sum())==cells
            assert np.isfinite(z[owner]).all()
            assert fingerprint('own',owner)==numeric['operand_fingerprints']['own']
            assert fingerprint('zs',p['z_start'])==numeric['operand_fingerprints']['zs']
            assert fingerprint('native_checkpoint_z',z)==numeric['checkpoint_z']
            yy,xx=np.nonzero(owner)
            idx=(yy.astype(np.int64)+box[0])*W+(xx.astype(np.int64)+box[2])
            assert idx.min()>=0 and idx.max()<H*W
            pos=np.searchsorted(prior,idx)
            found=pos<len(prior)
            found[found]=prior[pos[found]]==idx[found]
            assert not found.any()
            indices.append(idx)
            heights.append(z[owner].astype(np.float32))
            identities.append(np.full(cells,ti,np.int32))
        rows.append(dict(tile_id=ti,cells=cells,bbox=box,
                         numerical_input_digest=numeric['numeric_input_digest'],
                         checkpoint=pilot['checkpoint']))
    index=np.concatenate(indices)
    value=np.concatenate(heights)
    tile_id=np.concatenate(identities)
    order=np.argsort(index,kind='stable')
    index=index[order];value=value[order];tile_id=tile_id[order]
    assert len(index)==550263 and np.all(index[:-1]<index[1:])
    payload=report.parent/'CARRAND_TYPE3_RAW_OVERLAY_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream,native_index=index,raw_elevation_m=value,
                            owner_tile_id=tile_id,native_shape=np.array([H,W],np.int32))
    control=report.parent/'CARRAND_TYPE3_RAW_OVERLAY_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                owner_tiles=len(rows),raw_cells=len(index),rows=rows,
                                old_sparse_support_overlap=0,pairwise_owner_overlap=0,
                                owner_only_stitch=True,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                production_signature_certified=False,
                                partial_raw_overlay_only=True,
                                full_raw_field_complete=False,whole_fits_complete=False,
                                hydrology_complete=False,
                                scope='Candidate partial raw overlay from independently verified local-signature owner checkpoints; not final fitted terrain.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
