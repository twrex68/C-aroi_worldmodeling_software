"""Inventory actual prepared fitting membership across all67 growth regions.

No erosion or fitting is performed. Source-plan membership is compared with
saved prepared ownership, never used as a substitute for that ownership.
"""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def ref(path):
    return dict(path=path.relative_to(ROOT).as_posix(), **file_identity(path))


def source_fields(doc, box):
    """Read only group/type fields; retain exact source-grid coordinates."""
    keys = ('upl_group', 'upl_type')
    b = doc['native_bbox']
    assert b[0] <= box[0] < box[1] <= b[1] and b[2] <= box[2] < box[3] <= b[3]
    sl = (slice(box[0]-b[0], box[1]-b[0]), slice(box[2]-b[2], box[3]-b[2]))
    if doc.get('payload'):
        with np.load(bound(doc['payload']), allow_pickle=False) as f:
            return {k: f[k][sl].copy() for k in keys}
    # The original northern source is sparse, split into owned/background tiles.
    old = load_json(bound(doc['inputs']['movable_source']))
    shape = (box[1]-box[0], box[3]-box[2])
    seen = np.zeros(shape, bool)
    result = {}
    for row in [*old['tiles'], *doc['background_tiles']]:
        with np.load(bound(row['payload']), allow_pickle=False) as f:
            ids = f['native_index']; y, x = ids//8192-box[0], ids%8192-box[2]
            use = (y >= 0) & (y < shape[0]) & (x >= 0) & (x < shape[1])
            y, x = y[use], x[use]
            assert not seen[y, x].any()
            seen[y, x] = True
            for key in keys:
                a = f[key]
                if key not in result:
                    result[key] = np.empty(shape, a.dtype)
                assert a.dtype == result[key].dtype
                result[key][y, x] = a[use]
    assert seen.all()
    return result


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    ack = load_json(bound(cfg['inputs']['boundary_ack']))
    assert not ack['worker_active'] and ack['controller_pid'] == 40240
    assert ack['hold'] == cfg['inputs']['boundary_hold']
    support = load_json(bound(cfg['inputs']['fit_support']))
    deps = load_json(bound(cfg['inputs']['growth_dependencies']))
    assert support['passed'] and deps['passed']
    selected_groups = np.asarray([r['group'] for r in support['selected_group_records']])
    assert len(selected_groups) == 51
    h, w = support['native_shape']
    with np.load(bound(support['payload']), allow_pickle=False) as f:
        planned = np.unpackbits(f['packed_complete_fit_group_membership'], axis=1,
                                count=w, bitorder='little').astype(bool)
    post = load_json(bound(support['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as f:
        global_group = f['upl_group']
    assert planned.shape == global_group.shape == (h, w)
    assert int(planned.sum()) == support['complete_group_cells']
    # Full-grid ownership supports an exact overlap check, including nonuplands.
    owners = np.zeros((h, w), np.int16)
    covered = np.zeros((h, w), bool)
    excluded = np.zeros((h, w), np.uint8)
    region_rows = []
    native_indices, group_ids, types, region_ids = [], [], [], []
    required = set(deps['source_growth_regions_with_possible_held_pass_contacts'])
    assert {r['initial_region'] for r in cfg['preparations']} == required
    for row in cfg['preparations']:
        doc = load_json(bound(row['control']))
        assert doc['passed'] and doc['full_driver_prepared'] and all(doc['checks'].values())
        source = load_json(bound(row['source']))
        assert source['passed']
        ident = row['initial_region']; box = doc['native_bbox']
        src = source_fields(source, box)
        with np.load(bound(doc['payloads']['secondary']), allow_pickle=False) as f:
            own = f['owned']; protect = f['driver_protect']
            crest = f['ps_crest'] if 'ps_crest' in f.files else np.zeros_like(own)
            spur = f['ps_spur'] if 'ps_spur' in f.files else np.zeros_like(own)
            dom = f['post_saddle_domain'] if 'post_saddle_domain' in f.files else None
        assert own.dtype == np.bool_ and int(own.sum()) == doc['owned_cells']
        assert not (own & (protect | crest | spur)).any()
        if dom is not None:
            assert dom[own].all()
        sl = (slice(*box[:2]), slice(*box[2:]))
        assert own.shape == src['upl_group'].shape == owners[sl].shape
        occupied = owners[sl]
        assert not occupied[own].any(), ('overlapping_prepared_ownership', ident)
        occupied[own] = ident
        covered[sl] = True
        reason = protect.astype(np.uint8) | (crest.astype(np.uint8)*2) | (spur.astype(np.uint8)*4)
        if dom is not None:
            reason |= (~dom).astype(np.uint8)*8
        excluded[sl] |= reason
        actual = own & (src['upl_type'] > 0) & np.isin(src['upl_group'], selected_groups)
        assert np.array_equal(src['upl_group'][actual], global_group[sl][actual])
        y, x = np.where(actual)
        ids = (y+box[0])*w+x+box[2]
        native_indices.append(ids)
        group_ids.append(src['upl_group'][actual])
        types.append(src['upl_type'][actual])
        region_ids.append(np.full(len(ids), ident, np.int16))
        region_rows.append(dict(initial_region=ident, preparation=row['control'], source=row['source'],
            native_bbox=box, owned_cells=int(own.sum()), selected_fit_cells=len(ids),
            selected_groups=np.unique(src['upl_group'][actual]).tolist(),
            added_selected_cells_outside_source_plan=int((actual & ~planned[sl]).sum())))
        print('Prepared fitting membership region %03d: %d cells' % (ident, len(ids)), flush=True)
    ids = np.concatenate(native_indices); order = np.argsort(ids, kind='stable')
    ids = ids[order]; groups = np.concatenate(group_ids)[order]
    typ = np.concatenate(types)[order]; regions = np.concatenate(region_ids)[order]
    assert np.all(np.diff(ids) > 0)
    actual_mask = np.zeros((h, w), bool); actual_mask.ravel()[ids] = True
    missing = planned & ~actual_mask
    unresolved = missing & ((excluded == 0) | ~covered)
    extra = actual_mask & ~planned
    selected_rows = []
    for item in support['selected_group_records']:
        g = item['group']; m = groups == g; plan_m = planned & (global_group == g)
        source_count = int(plan_m.sum()); assert source_count == item['cells']
        region_values, counts = np.unique(regions[m], return_counts=True)
        selected_rows.append(dict(group=g, planned_source_cells=source_count,
            actual_prepared_cells=int(m.sum()), source_cells_excluded=int((missing & plan_m).sum()),
            unresolved_source_cells=int((unresolved & plan_m).sum()),
            added_prepared_cells=int((extra & (global_group == g)).sum()),
            actual_types=np.unique(typ[m]).tolist(),
            growth_regions=[dict(initial_region=int(r), prepared_cells=int(n)) for r,n in zip(region_values, counts)],
            whole_fit_ready=False))
    # Save missing/extra cells even when a closure check fails: evidence is retained.
    payload = report.parent/'CARRAND_PREPARED_FIT_MEMBERSHIP_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f, native_index=ids, source_group=groups, source_type=typ,
            initial_growth_region=regions, excluded_source_index=np.flatnonzero(missing),
            excluded_reason_bits=excluded[missing], uncovered_source_index=np.flatnonzero(missing & ~covered),
            unresolved_source_index=np.flatnonzero(unresolved), added_prepared_index=np.flatnonzero(extra),
            native_shape=np.asarray([h,w]))
    checks = dict(all67_actual_preparations_read=len(region_rows) == len(required) == 67,
        distinct_actual_owned_cells=int((owners > 0).sum()) == sum(r['owned_cells'] for r in region_rows),
        actual_membership_unique=bool(np.all(np.diff(ids) > 0)),
        all51_groups_accounted=len(selected_rows) == 51,
        every_source_plan_member_covered=bool(covered[planned].all()),
        every_missing_source_member_has_prepared_exclusion=not bool(unresolved.any()),
        all_actual_selected_groups_match_global_source=True,
        actual_plus_excluded_equals_source_plus_added=len(ids)+int(missing.sum()) == int(planned.sum()+extra.sum()),
        no_whole_fits_claimed=all(not r['whole_fit_ready'] for r in selected_rows))
    dest = report.parent/'CARRAND_PREPARED_FIT_MEMBERSHIP_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'],
        payload=ref(payload), regions=region_rows, groups=selected_rows,
        prepared_region_count=len(region_rows), total_owned_cells=int((owners > 0).sum()),
        planned_source_fit_cells=int(planned.sum()), actual_prepared_fit_cells=len(ids),
        excluded_source_cells=int(missing.sum()), unexplained_source_cells=int(unresolved.sum()),
        added_prepared_fit_cells=int(extra.sum()),
        prepared_membership_inventory_complete=all(checks.values()),
        independently_verified=False, raw_growth_complete=False, whole_fits_complete=False,
        scope='Exact inventory of all67 actual saved preparations for the51 selected fitting groups. Excluded and added cells are retained explicitly. Independent verification and complete raw growth, native return and spatial fit-context checks still precede fitting. No terrain or source array changed.'))
    write_new_json(report,dict(passed=all(checks.values()), control=ref(dest)))
