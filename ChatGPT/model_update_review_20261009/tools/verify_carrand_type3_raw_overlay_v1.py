"""Independently compare every sparse overlay height with its owner checkpoint."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

H,W=7572,8192


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    overlay=load_json(bound(cfg['inputs']['overlay']))
    screen=load_json(bound(cfg['inputs']['screen']))
    old=load_json(bound(cfg['inputs']['old_sparse_raw']))
    assert overlay['passed'] and screen['passed'] and old['passed']
    with np.load(bound(overlay['payload']),allow_pickle=False) as f:
        index=f['native_index'].copy()
        value=f['raw_elevation_m'].copy()
        tile=f['owner_tile_id'].copy()
        assert f['native_shape'].tolist()==[H,W]
    assert len(index)==len(value)==len(tile)==550263
    assert index.dtype==np.int64 and value.dtype==np.float32
    assert np.all(index[:-1]<index[1:]) and index.min()>=0 and index.max()<H*W
    with np.load(bound(old['payload']),allow_pickle=False) as f:
        prior=f['native_index'].copy()
    pos=np.searchsorted(prior,index)
    overlap=pos<len(prior)
    overlap[overlap]=prior[pos[overlap]]==index[overlap]
    assert not overlap.any()
    checked=0;rows=[]
    ready=[r for r in screen['candidates'] if r['ready_for_generic_type3_preparation']]
    assert len(ready)==24
    for row in ready:
        ti=row['tile_id'];cells=row['missing_cells'];box=row['bbox']
        prep=load_json(bound(cfg['inputs'][f'tile{ti}_pre_growth']))
        pilot=load_json(bound(cfg['inputs'][f'tile{ti}_pilot']))
        numeric=load_json(bound(cfg['inputs'][f'tile{ti}_numeric']))
        assert all(r['passed'] for r in (prep,pilot,numeric))
        with np.load(bound(prep['payload']),allow_pickle=False) as p, \
             np.load(bound(pilot['checkpoint']),allow_pickle=False) as c:
            owner=p['final_domain']
            assert owner.sum()==cells and p['native_bbox'].tolist()==box
            yy,xx=np.nonzero(owner)
            expected=(yy.astype(np.int64)+box[0])*W+(xx.astype(np.int64)+box[2])
            found=np.searchsorted(index,expected)
            assert np.all(found<len(index)) and np.array_equal(index[found],expected)
            assert np.array_equal(tile[found],np.full(cells,ti,np.int32))
            assert np.array_equal(value[found],c['z'][owner])
            assert numeric['checkpoint_z']['shape']==list(c['z'].shape)
        checked+=cells
        rows.append(dict(tile_id=ti,cells=cells,exact_checkpoint_owner_values=True))
    assert checked==len(index)==overlay['raw_cells']==550263
    assert np.array_equal(np.unique(tile),np.array(sorted(r['tile_id'] for r in ready),np.int32))
    control=report.parent/'CARRAND_TYPE3_RAW_OVERLAY_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],raw_cells=checked,
                                owner_tiles=len(rows),old_support_overlap=0,
                                sorted_unique_native_index=True,
                                every_owner_value_exact=True,rows=rows,
                                production_signature_certified=False,
                                partial_raw_overlay_only=True,
                                full_raw_field_complete=False,whole_fits_complete=False,
                                hydrology_complete=False,
                                scope='Independent sparse-index/owner-value verification of the partial type-3 raw overlay.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
