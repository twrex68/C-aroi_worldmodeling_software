"""Test whether original initial-growth domain extends beyond sparse fit support.

This uses the original line2004 predicate on the saved source/carry fields;
later pass/domain edits and pre-growth height transforms are separate gates.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    assert full['passed'] and full['full_native_source_tiles_complete'] and raw['passed']
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        index = d['native_index']
    assert len(index) == 12379258
    support = np.zeros(7572*8192, bool)
    support[index] = True
    assert int(support.sum()) == len(index)
    support = support.reshape((7572, 8192))
    stats = dict(initial_domain=0, initial_domain_on_support=0,
                 initial_domain_off_support=0, upland_type_off_support=0,
                 lem_extra_off_support=0, legacy_class12_off_support=0)
    outside_tiles = []
    count = 0
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                cls = d['legacy_cls']
                protect = d['driver_protect']
                u = d['u_shape']
                extra = d['lem_extra']
                upland = d['upl_type']
                assert cls.shape == protect.shape == u.shape == extra.shape == upland.shape
                domain = ~protect & (u > 0) & (np.isin(cls, (4, 5, 6, 11)) | extra)
                off = ~support[y0:y1, x0:x1]
                outside = domain & off
                n = int(outside.sum())
                stats['initial_domain'] += int(domain.sum())
                stats['initial_domain_on_support'] += int(np.count_nonzero(domain & ~off))
                stats['initial_domain_off_support'] += n
                stats['upland_type_off_support'] += int(np.count_nonzero((upland > 0) & off))
                stats['lem_extra_off_support'] += int(np.count_nonzero(extra & off))
                stats['legacy_class12_off_support'] += int(np.count_nonzero((cls == 12) & off))
                if n:
                    outside_tiles.append(dict(tile_id=tile['tile_id'], initial_domain_off_support=n))
            count += 1
    assert count == 1920
    assert stats['initial_domain'] == stats['initial_domain_on_support']+stats['initial_domain_off_support']
    dest = report.parent / 'CARRAND_INITIAL_DOMAIN_SUPPORT_CHECK_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              native_cells=62029824, support_cells=len(index),
                              tiles=count, counts=stats, outside_tiles=outside_tiles,
                              initial_domain_covered=(stats['initial_domain_off_support'] == 0),
                              whole_prefit_complement_proven=False,
                              whole_fits_complete=False,
                              scope='Original initial-domain membership only; later pass/domain edits and height changes are unproved.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
