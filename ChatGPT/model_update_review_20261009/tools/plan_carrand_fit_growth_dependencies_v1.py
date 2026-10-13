"""Locate all missing northern fit members in complete source growth regions.

This is a dependency inventory, not terrain preparation or a solve. Source
regions precede fixed-water exclusions and D47's held-saddle preparation.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values():
        bound(ref)
    docs = {k: load_json(bound(cfg['inputs'][k])) for k in
            ('initial_domain', 'fit_support', 'owned_membership', 'held_passes')}
    assert all(d['passed'] for d in docs.values())
    initial, fit, owned, passes = (docs[k] for k in
                                  ('initial_domain', 'fit_support', 'owned_membership', 'held_passes'))
    h, w = initial['native_shape']
    assert (h, w) == (7572, 8192)
    with np.load(bound(initial['payload']), allow_pickle=False) as f:
        domain = np.unpackbits(f['packed_initial_source_domain'], axis=1,
                               count=w, bitorder='little').astype(bool)
    yy, xx = np.mgrid[-4:5, -4:5]
    near = ndi.binary_dilation(domain, structure=yy*yy+xx*xx <= 16)
    labels, n = ndi.label(near, np.ones((3, 3), bool))
    del near
    counts = np.bincount(labels.ravel(), minlength=n+1)
    objects = ndi.find_objects(labels)
    records = {r['label']: r for r in initial['groups']}
    topology_exact = n == len(records)
    for ident, sl in enumerate(objects, 1):
        r = records[ident]
        box = [sl[0].start, sl[0].stop, sl[1].start, sl[1].stop]
        first = sl[0].start*w+sl[1].start+int(np.flatnonzero(labels[sl[0].start, sl[1]] == ident)[0])
        topology_exact &= r['cells'] == int(counts[ident]) and r['bbox'] == box and r['first'] == first
    assert topology_exact, 'Full source-region topology differs from the preserved streaming proof'
    with np.load(bound(fit['payload']), allow_pickle=False) as f:
        fit_mask = np.unpackbits(f['packed_complete_fit_group_membership'], axis=1,
                                 count=w, bitorder='little').astype(bool)
    selected = np.flatnonzero(fit_mask)
    assert len(selected) == fit['complete_group_cells'] and domain.ravel()[selected].all()
    del fit_mask
    with np.load(bound(owned['payload']), allow_pickle=False) as f:
        own_idx, own_group = f['native_index'], f['source_group']
    assert np.all(np.diff(own_idx) > 0)
    pos = np.searchsorted(own_idx, selected)
    present = pos < len(own_idx)
    present[present] &= own_idx[pos[present]] == selected[present]
    post = load_json(bound(fit['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as f:
        group_map = f['upl_group']
    source_group = group_map.ravel()[selected]
    region = labels.ravel()[selected]
    same_group = np.array_equal(source_group[present], own_group[pos[present]])
    assert same_group and (region > 0).all()
    del group_map, own_idx, own_group, pos
    group_records = []
    for g in fit['selected_group_records']:
        use = source_group == g['group']
        ids, nc = np.unique(region[use], return_counts=True)
        assert int(use.sum()) == g['cells']
        group_records.append(dict(group=g['group'], source_cells=g['cells'],
            already_owned=int((use & present).sum()), missing_owned=int((use & ~present).sum()),
            initial_growth_regions=[dict(label=int(k), fit_cells=int(v)) for k, v in zip(ids, nc)]))

    # D47 can alter dom only inside a held saddle's padded rectangle. Four
    # additional cells cover its group dilation. Join every touched source
    # region conservatively; this never claims that a saddle actually joins it.
    pass_boxes = []
    graph = {k: set() for k in records}
    for p in passes['components']:
        b = p['padded_bbox']
        b4 = [max(0, b[0]-4), min(h, b[1]+4), max(0, b[2]-4), min(w, b[3]+4)]
        ids = [int(k) for k in np.unique(labels[b4[0]:b4[1], b4[2]:b4[3]]) if k > 0]
        pass_boxes.append(dict(pass_label=p['label'], padded_bbox=b, group_contact_bbox=b4,
                               possible_initial_regions=ids))
        for k in ids:
            graph[k].update(set(ids)-{k})
    direct = {int(k) for k in region}
    reached = set(direct)
    while True:
        nxt = {v for k in reached for v in graph[k]}-reached
        if not nxt:
            break
        reached.update(nxt)
    selected_passes = [p for p in pass_boxes if set(p['possible_initial_regions']) & reached]
    # A selected pass may also touch another selected pass without an original
    # domain cell between them. Include this contact in the conservative closure.
    selected_pass_ids = {p['pass_label'] for p in selected_passes}
    while True:
        changed = False
        selected_passes = [p for p in pass_boxes if p['pass_label'] in selected_pass_ids]
        for p in pass_boxes:
            b = p['group_contact_bbox']
            contact = bool(set(p['possible_initial_regions']) & reached)
            contact |= any(b[0] < q['group_contact_bbox'][1] and b[1] > q['group_contact_bbox'][0]
                           and b[2] < q['group_contact_bbox'][3] and b[3] > q['group_contact_bbox'][2]
                           for q in selected_passes)
            if contact:
                old = len(reached)+len(selected_pass_ids)
                reached.update(p['possible_initial_regions']); selected_pass_ids.add(p['pass_label'])
                changed |= len(reached)+len(selected_pass_ids) != old
        if not changed:
            break
    selected_passes = [p for p in pass_boxes if p['pass_label'] in selected_pass_ids]
    source_counts = np.bincount(labels[domain], minlength=n+1)
    region_records = []
    for ident in sorted(reached):
        r = records[ident]; b = r['bbox']; use = region == ident
        pad = [max(0, b[0]-24), min(h, b[1]+24), max(0, b[2]-24), min(w, b[3]+24)]
        region_records.append(dict(**r, source_domain_cells=int(source_counts[ident]),
            needed_fit_cells=int(use.sum()), already_owned_fit_cells=int((use & present).sum()),
            missing_owned_fit_cells=int((use & ~present).sum()), source_buffer_bbox=pad,
            source_buffer_cells=(pad[1]-pad[0])*(pad[3]-pad[2]),
            touching_held_passes=[p['pass_label'] for p in selected_passes if ident in p['possible_initial_regions']],
            actual_prepared_growth_region_verified=False))
    missing = ~present
    payload = report.parent/'CARRAND_MISSING_FIT_MEMBERS_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f, native_index=selected[missing], source_group=source_group[missing],
                            initial_growth_region=region[missing], native_shape=np.asarray([h, w]))
    checks = dict(full_native_source_topology_reproduced=bool(topology_exact),
        complete_source_fit_membership_count_exact=len(selected) == fit['complete_group_cells'],
        every_fit_member_inside_positive_initial_domain=True,
        owned_source_groups_exact=bool(same_group),
        current_owned_upland_count_exact=int(present.sum()) == owned['owned_upland_cells'],
        missing_plus_current_equals_full_source_count=int(missing.sum()+present.sum()) == len(selected),
        group_and_region_missing_counts_exact=sum(r['missing_owned'] for r in group_records) == int(missing.sum())
             == sum(r['missing_owned_fit_cells'] for r in region_records),
        whole_fits_not_admitted=True)
    result = dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'], native_shape=[h, w],
        payload=dict(path=payload.relative_to(ROOT).as_posix(), **file_identity(payload)),
        full_fit_source_cells=len(selected), current_owned_fit_cells=int(present.sum()),
        missing_owned_fit_cells=int(missing.sum()), source_growth_regions_direct=sorted(direct),
        source_growth_regions_with_possible_held_pass_contacts=sorted(reached),
        fit_groups=group_records, source_regions=region_records, held_passes=selected_passes,
        source_region_domain_cells=sum(r['source_domain_cells'] for r in region_records),
        terrain_prepared=False, erosion_launched=False, whole_fits_complete=False,
        scope='Exact source-stage mapping of all missing northern fit members to complete initial growth regions. Held-pass contacts are conservative dependency bounds, not accepted geometry. Current fixed-water/island exclusions, actual saddle preparation, complete numeric context and actual growth-group/working-grid proof must precede any additional erosion. Existing northern checkpoints are unchanged.')
    control = report.parent/'CARRAND_FIT_GROWTH_DEPENDENCIES_v1.json'
    write_new_json(control, result)
    write_new_json(report, dict(passed=result['passed'], control=dict(path=control.relative_to(ROOT).as_posix(), **file_identity(control))))
