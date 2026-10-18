"""Qualify the completed rows-up checkpoint using the driver's owner-only merge."""
import hashlib
import json
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    failed=load_json(bound(cfg['inputs']['failed_pilot']))
    prepared=load_json(bound(cfg['inputs']['pre_growth']))
    tile=load_json(bound(cfg['inputs']['tile_context']))
    source=bound(cfg['inputs']['driver']).read_text(encoding='utf-8')
    assert not failed['passed'] and prepared['passed'] and tile['passed']
    assert 'assert np.array_equal(z[~own]' in failed['result']['error']
    assert "z[sl][own] = d_['z'][own]" in source.splitlines()[2848]
    assert tile['tile_id']==28 and prepared['native_bbox']==[3380,3584,4465,4775]
    with np.load(bound(cfg['inputs']['checkpoint']),allow_pickle=False) as raw, \
         np.load(bound(prepared['payload']),allow_pickle=False) as pre:
        box=raw['bbox'].tolist()
        z=raw['z']
        meta=json.loads(str(raw['meta']))
        own=pre['owner_mask']
        before=pre['z_start']
        assert box==prepared['native_bbox'] and z.shape==own.shape==before.shape
        assert z.dtype==np.float32 and np.isfinite(z).all()
        assert meta['tile']==28 and meta['groups']==1 and meta['own_px']==22182
        assert meta['tile_px']==63240 and meta['steps']==300 and meta['stopped_at'] is None
        assert meta['resampled'] and meta['no_stop']
        assert meta['iso_mode']=='fine' and meta['iso_factor']==1.28
        assert meta['sig'].startswith('carrand-tile28-certified-type2-pre-growth-pilot-v1|')
        nonowner_changed=int(np.count_nonzero(z[~own]!=before[~own]))
        assert nonowner_changed==41016
        stitched=np.where(own,z,before)
        assert np.array_equal(stitched[~own],before[~own])
        assert np.array_equal(stitched[own],z[own])
        owned_sha=hashlib.sha256(np.ascontiguousarray(z[own]).tobytes()).hexdigest()
        stitch_sha=hashlib.sha256(stitched.tobytes()).hexdigest()
    control=report.parent/'CARRAND_TILE28_GROWTH_PILOT_RECOVERED_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],tile=28,group=240,
                                native_bbox=box,meta=meta,
                                checkpoint=cfg['inputs']['checkpoint'],
                                journal_path='ChatGPT/world_model/evidence/carrand_tile28_pilot_v1.work/tile_0028_part.journal',
                                original_v48_tile_job_executed=True,
                                original_v48_owner_only_stitch_line=2849,
                                nonowned_resampled_cells_changed=nonowner_changed,
                                owned_raw_sha256=owned_sha,owner_only_stitched_sha256=stitch_sha,
                                production_signature=False,
                                independent_growth_check_pending=True,
                                full_raw_complement_complete=False,whole_fits_complete=False,
                                scope='Completed original rows-up pilot recovered from a failed wrapper; only owner cells enter raw terrain.'))
    write_new_json(report,dict(passed=True,
                               control=dict(path=control.relative_to(ROOT).as_posix(),
                                            **file_identity(control))))
