"""Map missing initial-growth cells by full-sheet connected component.

This is a read-only resource/geometry inventory. Original pass edits and
numerical growth are not run here.
"""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    full = load_json(bound(cfg['inputs']['full_native_control']))
    raw = load_json(bound(cfg['inputs']['raw_control']))
    prior = load_json(bound(cfg['inputs']['initial_domain_control']))
    assert all(x['passed'] for x in (full, raw, prior))
    shape = (7572, 8192)
    domain = np.zeros(shape, bool)
    support = np.zeros(domain.size, bool)
    with np.load(bound(raw['payload']), allow_pickle=False) as d:
        support_index = d['native_index']
    support[support_index] = True
    support = support.reshape(shape)
    tile_count = 0
    for group in full['groups']:
        control = load_json(bound(group['producer_control']))
        for tile in control['tiles']:
            y0, y1, x0, x1 = tile['bbox']
            with np.load(bound(tile['payload']), allow_pickle=False) as d:
                cls = d['legacy_cls']
                protect = d['driver_protect']
                u = d['u_shape']
                extra = d['lem_extra']
                domain[y0:y1, x0:x1] = ~protect & (u > 0) & (np.isin(cls, (4, 5, 6, 11)) | extra)
            tile_count += 1
    assert tile_count == 1920
    n = int(domain.sum())
    outside = domain & ~support
    no = int(outside.sum())
    assert n == prior['counts']['initial_domain'] == 10996231
    assert no == prior['counts']['initial_domain_off_support'] == 3399590
    labels, components = ndimage.label(domain, np.ones((3, 3), bool))
    all_sizes = np.bincount(labels[domain], minlength=components+1)
    outside_sizes = np.bincount(labels[outside], minlength=components+1)
    support_sizes = all_sizes-outside_sizes
    assert int(outside_sizes.sum()) == no and int(all_sizes.sum()) == n
    affected = np.flatnonzero(outside_sizes[1:] > 0)+1
    rows = [dict(component_id=int(i), domain_cells=int(all_sizes[i]),
                 outside_support_cells=int(outside_sizes[i]),
                 inside_support_cells=int(support_sizes[i]),
                 crosses_support_boundary=bool(support_sizes[i] > 0)) for i in affected]
    rows.sort(key=lambda row: (-row['outside_support_cells'], row['component_id']))
    dest = report.parent / 'CARRAND_INITIAL_DOMAIN_COMPLEMENT_COMPONENTS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'],
                              native_shape=list(shape), tiles=tile_count,
                              initial_domain_cells=n, outside_support_cells=no,
                              initial_components=int(components),
                              affected_components=len(rows),
                              crossing_components=sum(row['crosses_support_boundary'] for row in rows),
                              components=rows,
                              later_domain_edits_included=False,
                              current_raw_complement_complete=False,
                              whole_fits_complete=False,
                              scope='Initial-domain component inventory only; no raw growth, full fit or hydrology.'))
    write_new_json(report, dict(passed=True,
                                control=dict(path=dest.relative_to(ROOT).as_posix(),
                                             **file_identity(dest))))
