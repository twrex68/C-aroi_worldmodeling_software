"""Fresh-process crop oracle for every saved fitting denominator and probe cell."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values():
        bound(ref)
    candidate = load_json(bound(cfg['inputs']['candidate']))
    membership = load_json(bound(candidate['inputs']['membership']))
    followers=load_json(bound(cfg['inputs']['followers']))
    support = load_json(bound(membership['inputs']['fit_support']))
    post = load_json(bound(support['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']), allow_pickle=False) as payload:
        groups = payload['upl_group']
    with np.load(bound(membership['payload']), allow_pickle=False) as payload:
        excluded = payload['excluded_source_index']
    with np.load(bound(followers['expanded_core_payload']),allow_pickle=False) as payload:
        ids=payload['native_index'];gid=payload['source_group']
    with np.load(bound(candidate['payload']), allow_pickle=False) as payload:
        actual_ids = payload['native_index']; den = payload['denominator']
        scale = payload['reference_probe_scale']; offset = payload['reference_probe_offset']
    assert candidate['passed'] and np.array_equal(ids, actual_ids)
    selected = np.unique(gid); sigma = candidate['sigma_pixels']; radius = candidate['kernel_radius_pixels']
    h, w = groups.shape
    verified = []; all_checks = []
    for row in candidate['windows']:
        g = row['group']; mask = gid == g; member = ids[mask]
        b = row['crop_bbox']; local_groups = groups[b[0]:b[1],b[2]:b[3]]
        local_u = np.isin(local_groups, selected)
        ey, ex = excluded//w-b[0], excluded%w-b[2]
        inside = (ey>=0)&(ey<local_u.shape[0])&(ex>=0)&(ex<local_u.shape[1])
        local_u[ey[inside], ex[inside]] = False
        yy, xx = member//w-b[0], member%w-b[2]
        expected_members = np.flatnonzero(local_u & (local_groups == g))
        expected_native = (expected_members//local_u.shape[1]+b[0])*w+expected_members%local_u.shape[1]+b[2]
        assert np.array_equal(expected_native, member)
        # Distance to any other source group is computed by a different
        # algorithm than the producer's maximum-filter support scan.
        other = (local_groups>0)&~np.isin(local_groups, selected)
        distance = ndimage.distance_transform_cdt(~other, metric='chessboard') if other.any() else None
        safe = distance is None or bool((distance[yy,xx] > radius).all())
        d = ndimage.gaussian_filter(local_u.astype(np.float32), sigma)
        vals = [.25+(local_groups%17).astype(np.float64)/7,
                ((local_groups.astype(np.int64)*13)%31).astype(np.float64)-15]
        outputs = []
        for value in vals:
            field = np.zeros(local_u.shape, np.float32)
            field[local_u] = value[local_u]
            num = ndimage.gaussian_filter(field, sigma)
            outputs.append((num/np.maximum(d,1e-6))[yy,xx])
        checks = dict(crop_member_set_exact=True, external_distance_clear=safe,
                      every_denominator_bit_exact=np.array_equal(d[yy,xx],den[mask]),
                      every_scale_probe_bit_exact=np.array_equal(outputs[0],scale[mask]),
                      every_offset_probe_bit_exact=np.array_equal(outputs[1],offset[mask]))
        verified.append(dict(group=g,cells=len(member),checks=checks))
        all_checks.extend(checks.values())
    previous=load_json(bound(cfg['inputs']['previous_spread']))
    with np.load(bound(previous['payload']),allow_pickle=False) as old:
        pos=np.searchsorted(ids,old['native_index'])
        assert np.array_equal(ids[pos],old['native_index'])
        assert np.array_equal(den[pos],old['denominator'])
        assert np.array_equal(scale[pos],old['reference_probe_scale']) and np.array_equal(offset[pos],old['reference_probe_offset'])
    checks = dict(all55_group_crops_verified=len(verified)==55 and all(all_checks),
                  all5300166_native_members_verified=sum(r['cells'] for r in verified)==len(ids)==5300166,
                  all_previous51_group_operands_unchanged=True,
                  saved_denominator_and_two_probes_reproduced=True, whole_fit_not_claimed=not candidate['whole_fits_complete'])
    destination = report.parent/'CARRAND_EXPANDED_SPREAD_VERIFIED_v1.json'
    write_new_json(destination, dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],groups=verified,
        native_cells_verified=len(ids),kernel_radius_pixels=radius,
        scope='Independent cropped calculation checks every denominator and both coefficient probes for all55 complete prepared groups; all previous51-group operands remain bit-exact. The producer used the original full-native operator. No unfinished growth was fitted; other post-fit spatial operators and actual whole fits remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=destination.relative_to(ROOT).as_posix(),**file_identity(destination))))
