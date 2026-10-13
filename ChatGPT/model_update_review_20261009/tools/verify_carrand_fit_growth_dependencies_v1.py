"""Independent set difference and per-region EDT dependency verification."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values():
        bound(ref)
    result = load_json(bound(cfg['inputs']['candidate']))
    assert result['passed']
    fit = load_json(bound(result['inputs']['fit_support']))
    initial = load_json(bound(result['inputs']['initial_domain']))
    owned = load_json(bound(result['inputs']['owned_membership']))
    post = load_json(bound(fit['inputs']['postpass']))
    h, w = initial['native_shape']
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as f:
        group = f['upl_group']
    lookup = np.zeros(int(group.max())+1, bool)
    lookup[[r['group'] for r in fit['selected_group_records']]] = True
    needed = lookup[group]
    with np.load(bound(owned['payload']), allow_pickle=False) as f:
        own_idx = f['native_index']
    needed.ravel()[own_idx] = False
    expected = np.flatnonzero(needed)
    del needed, lookup, own_idx
    with np.load(bound(result['payload']), allow_pickle=False) as f:
        index, saved_group, saved_region = f['native_index'], f['source_group'], f['initial_growth_region']
    checks = dict(all_missing_native_indices_exact=np.array_equal(expected, index),
                  all_missing_source_groups_exact=np.array_equal(group.ravel()[expected], saved_group))
    del expected, group
    with np.load(bound(initial['payload']), allow_pickle=False) as f:
        domain = np.unpackbits(f['packed_initial_source_domain'], axis=1, count=w, bitorder='little').astype(bool)
    checked = np.zeros(len(index), bool)
    source_records = {r['label']: r for r in initial['groups']}
    region_checks = []
    for row in result['source_regions']:
        ident = row['label']; original = source_records[ident]; b = original['bbox']
        # Five cells exceed the group dilation radius; interior crop edges
        # cannot affect this complete component's four-cell distance test.
        cb = [max(0, b[0]-5), min(h, b[1]+5), max(0, b[2]-5), min(w, b[3]+5)]
        mask = domain[cb[0]:cb[1], cb[2]:cb[3]]
        near = ndi.distance_transform_edt(~mask) <= 4
        local, _ = ndi.label(near, np.ones((3, 3), bool))
        first = original['first']; sy, sx = first//w-cb[0], first%w-cb[2]
        label = local[sy, sx]; assert label > 0
        component = local == label
        yy = np.flatnonzero(component.any(1)); xx = np.flatnonzero(component.any(0))
        bbox = [int(yy[0]+cb[0]), int(yy[-1]+cb[0]+1), int(xx[0]+cb[2]), int(xx[-1]+cb[2]+1)]
        claimed = saved_region == ident
        iy, ix = index[claimed]//w-cb[0], index[claimed]%w-cb[2]
        inside = bool(np.all((iy >= 0) & (iy < mask.shape[0]) & (ix >= 0) & (ix < mask.shape[1])))
        members_exact = inside and bool((component[iy, ix] & mask[iy, ix]).all())
        ok = bbox == original['bbox'] and int(component.sum()) == original['cells']
        ok &= int((component & mask).sum()) == row['source_domain_cells']
        ok &= members_exact and int(claimed.sum()) == row['missing_owned_fit_cells']
        region_checks.append(dict(label=ident, passed=bool(ok), checked_missing=int(claimed.sum())))
        checked |= claimed
    checks['all_reported_source_regions_reproduced_with_edt'] = all(r['passed'] for r in region_checks)
    checks['every_missing_member_has_certified_initial_region'] = bool(checked.all())
    checks['complete_missing_count_matches'] = len(index) == result['missing_owned_fit_cells']
    # Ensure a conservative held-pass edge cannot leave the proposed closure.
    held = load_json(bound(result['inputs']['held_passes']))
    selected_passes = {p['pass_label'] for p in result['held_passes']}
    contacts_complete = True
    for p in held['components']:
        b = p['padded_bbox']; b4 = [max(0,b[0]-4), min(h,b[1]+4), max(0,b[2]-4), min(w,b[3]+4)]
        overlaps = any(b4[0] < q['group_contact_bbox'][1] and b4[1] > q['group_contact_bbox'][0]
                       and b4[2] < q['group_contact_bbox'][3] and b4[3] > q['group_contact_bbox'][2]
                       for q in result['held_passes'])
        contacts_complete &= not overlaps or p['label'] in selected_passes
    checks['held_pass_rectangle_contacts_closed'] = contacts_complete
    checks['no_false_prepared_or_fit_completion'] = not any(result[k] for k in ('terrain_prepared','erosion_launched','whole_fits_complete'))
    dest = report.parent/'CARRAND_FIT_GROWTH_DEPENDENCIES_VERIFIED_v1.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks={k:bool(v) for k,v in checks.items()},
        inputs=cfg['inputs'], source_regions=region_checks, missing_fit_cells_checked=len(index),
        initial_region_membership_verified=True, actual_prepared_growth_regions_verified=False,
        scope='Independent global source-group set difference and separate full-component EDT checks for every missing member. This certifies dependency identities before fixed-water and saddle preparation; it does not certify future growth grouping, solve resources, terrain heights or final fits.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
