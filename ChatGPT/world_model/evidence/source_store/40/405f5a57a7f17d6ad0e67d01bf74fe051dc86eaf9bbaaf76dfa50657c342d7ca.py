"""Independently replay texture growth candidates and close held-pass contacts.

This is source admission, not erosion. Integer disk dilation independently
checks the earlier EDT grouping over the complete native domain.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for r in cfg['inputs'].values():
        bound(r)
    docs = {k: load_json(bound(cfg['inputs'][k])) for k in
            ('candidate', 'initial_domain', 'held_passes', 'postfit_context', 'texture_source', 'membership')}
    assert all(d['passed'] for d in docs.values())
    candidate, initial, passes, context, source, membership = (docs[k] for k in
            ('candidate', 'initial_domain', 'held_passes', 'postfit_context', 'texture_source', 'membership'))
    h, w = initial['native_shape']
    with np.load(bound(initial['payload']), allow_pickle=False) as f:
        domain = np.unpackbits(f['packed_initial_source_domain'], axis=1, count=w, bitorder='little').astype(bool)
    dy, dx = np.mgrid[-4:5, -4:5]
    labels, n = ndi.label(ndi.binary_dilation(domain, structure=dy*dy+dx*dx <= 16), np.ones((3, 3), bool))
    records = {r['label']: r for r in initial['groups']}
    assert n == len(records)
    counts = np.bincount(labels.ravel())
    for ident, sl in enumerate(ndi.find_objects(labels), 1):
        r = records[ident]
        b = [sl[0].start, sl[0].stop, sl[1].start, sl[1].stop]
        first = b[0]*w+b[2]+int(np.flatnonzero(labels[b[0], sl[1]] == ident)[0])
        assert r['bbox'] == b and r['cells'] == counts[ident] and r['first'] == first
    with np.load(bound(context['payload']), allow_pickle=False) as f:
        owners = f['owners']
        support = np.unpackbits(f['packed_texture_support'], axis=1, count=w, bitorder='little').astype(bool)
        covered = np.unpackbits(f['packed_source_covered'], axis=1, count=w, bitorder='little').astype(bool)
        protected = np.unpackbits(f['packed_protected_in_every_covering_preparation'], axis=1, count=w, bitorder='little').astype(bool)
    possible = support & (owners == 0) & domain
    possible[covered & protected] = False
    additions = np.zeros((h, w), bool)
    for row in membership['regions']:
        prep = load_json(bound(row['preparation'])); b = prep['native_bbox']
        with np.load(bound(prep['payloads']['secondary']), allow_pickle=False) as f:
            if 'post_saddle_domain' not in f.files:
                continue
            yy, xx = np.nonzero(f['post_saddle_domain'] & ~f['driver_protect'])
        index = (yy+b[0])*w+xx+b[2]
        use = support.ravel()[index] & (owners.ravel()[index] == 0)
        additions.ravel()[index[use]] = True
    possible |= additions
    with np.load(bound(source['payload']), allow_pickle=False) as f:
        new_ids, new_possible = f['native_index'], f['pre_saddle_growth_candidate']
    assert not covered.ravel()[new_ids].any()
    possible.ravel()[new_ids] = new_possible
    ids = np.flatnonzero(possible)
    with np.load(bound(candidate['payload']), allow_pickle=False) as f:
        assert np.array_equal(ids, f['native_index'])
        assert np.array_equal(labels.ravel()[ids], f['initial_growth_region'])
        assert np.array_equal(~covered.ravel()[ids], f['outside_original_source_coverage'])
        assert np.array_equal(additions.ravel()[ids], f['post_saddle_addition'])
    assert len(ids) == candidate['unresolved_growth_candidate_cells'] and (labels.ravel()[ids] > 0).all()
    direct = set(int(k) for k in np.unique(labels.ravel()[ids]))
    assert direct == {r['label'] for r in candidate['source_groups']}
    boxes = []
    for p in passes['components']:
        b = p['padded_bbox']; q = [max(0, b[0]-4), min(h, b[1]+4), max(0, b[2]-4), min(w, b[3]+4)]
        contacts = [int(k) for k in np.unique(labels[q[0]:q[1], q[2]:q[3]]) if k > 0]
        boxes.append(dict(pass_label=p['label'], padded_bbox=b, group_contact_bbox=q, possible_initial_regions=contacts))
    reached = set(direct); selected = set()
    while True:
        old = (len(reached), len(selected))
        for p in boxes:
            b = p['group_contact_bbox']
            contact = bool(reached.intersection(p['possible_initial_regions']))
            for q in boxes:
                if q['pass_label'] not in selected:
                    continue
                c = q['group_contact_bbox']
                contact |= b[0] < c[1] and b[1] > c[0] and b[2] < c[3] and b[3] > c[2]
            if contact:
                selected.add(p['pass_label']); reached.update(p['possible_initial_regions'])
        if old == (len(reached), len(selected)):
            break
    existing = {r['initial_region'] for r in membership['regions']}
    source_counts = np.bincount(labels[domain], minlength=n+1)
    rows = []
    for ident in sorted(reached-existing):
        r = records[ident]; b = r['bbox']
        pad = [max(0, b[0]-24), min(h, b[1]+24), max(0, b[2]-24), min(w, b[3]+24)]
        rows.append(dict(**r, source_domain_cells=int(source_counts[ident]),
            needed_texture_cells=int((labels.ravel()[ids] == ident).sum()),
            source_buffer_bbox=pad, source_buffer_cells=(pad[1]-pad[0])*(pad[3]-pad[2]),
            touching_held_passes=[p['pass_label'] for p in boxes if p['pass_label'] in selected and ident in p['possible_initial_regions']],
            actual_prepared_growth_region_verified=False))
    checks = dict(full_global_disk_topology_exact=True, candidate_membership_independently_replayed=True,
        all_candidates_in_initial_groups=True, all_candidates_outside_existing_owned_regions=not bool(direct & existing),
        all_candidates_covered_by_selected_regions=direct.issubset(reached),
        required_texture_counts_exact=sum(r['needed_texture_cells'] for r in rows) == len(ids))
    dest = report.parent/'CARRAND_TEXTURE_ADMISSION_DEPENDENCIES_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'],
        native_shape=[h, w], candidate_cells=len(ids), existing_prepared_regions=sorted(existing),
        source_growth_regions_direct=sorted(direct), source_growth_regions_with_possible_held_pass_contacts=sorted(reached),
        existing_regions_reached_by_pass_closure=sorted(reached & existing), source_regions=rows,
        held_passes=[p for p in boxes if p['pass_label'] in selected],
        source_region_domain_cells=sum(r['source_domain_cells'] for r in rows),
        source_buffer_cells=sum(r['source_buffer_cells'] for r in rows),
        numeric_source_exported=False, full_driver_prepared=False, terrain_grown=False,
        scope='Independent complete candidate replay and global disk topology; conservative held-pass closure. Exact physical exclusions and source/preparation/erosion remain separate gates.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
