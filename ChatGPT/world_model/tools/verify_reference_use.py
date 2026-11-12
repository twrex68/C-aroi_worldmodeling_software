"""Independent direct-cell readback of reference-use measurements and limits.

REUSE CHECK: exact saved source identities and existing independent-readback
patterns. Deliberately does not import the producer or its descriptor helpers;
uses four source slices, direct span intersections and disk dilation as oracles.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
from scipy.ndimage import binary_dilation


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--profile', type=Path, required=True)
    ap.add_argument('--qualification', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    root = args.project.resolve()
    read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
    sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    profile, report = read(args.profile), read(args.qualification)
    identities = {}
    def bound(item):
        p = (root / item['path']).resolve()
        assert p.is_relative_to(root)
        if str(p) not in identities:
            identities[str(p)] = sha(p)
        assert identities[str(p)] == item['sha256']
        return p
    def array(item, key):
        with np.load(bound(item), allow_pickle=False) as f:
            return f[key]
    source = read(bound(report['source_manifest']))
    current = read(args.qualification.parent / 'manifest.json')
    allowed = {'reference_banks', 'derived_from', 'reference_inventory_revision'}
    assert {k:v for k,v in source.items() if k not in allowed} == {k:v for k,v in current.items() if k not in allowed}
    old = {e['id']: e for e in source['reference_banks'][0]['examples']}
    assert {e['id'] for e in current['reference_banks'][0]['examples']} == set(old)
    verified_frames = verified_distributions = total_cells = 0
    for row in report['sources']:
        saved = read(bound(row['evidence']))
        prior = old[row['id']]['representative_sample']
        assert [f['frame'] for f in saved['frames']] == prior['frames']
        contract = saved['consumer_contract']
        assert contract['permitted_uses'] == ['relative_landform_comparison']
        assert set(contract['prohibited_uses']) == {'absolute_height_fusion', 'calibrated_error_weights', 'erosion_rate_calibration', 'earth_patch_seed'}
        assert contract['uncertainty']['local_error_sigma_m'] is None
        assert contract['uncertainty']['inverse_variance_weight'] is None
        for item in contract['source_evidence'] + contract['acceptance_evidence']:
            bound(item)
        for saved_frame in saved['frames']:
            f, d = saved_frame['frame'], saved_frame['descriptors']
            z, m = array(f['source'], f['height_key']), array(f['mask'], f['mask_key'])
            assert d['source_spacing_m'] == 25 and d['target_spacing_m'] == 50
            assert d['eligible_source_cells'] == int(m.sum())
            h, w = (v // 2 for v in z.shape)
            pieces = [(slice(i, 2*h, 2), slice(j, 2*w, 2)) for i in range(2) for j in range(2)]
            valid = np.ones((h, w), bool)
            mean = np.zeros((h, w), np.float64)
            for selection in pieces:
                valid &= m[selection]
                mean += np.where(m[selection], z[selection], 0).astype(np.float64) * .25
            masks = {'landscape_context': valid}
            if 'roles' in f:
                roles = array(f['roles'], f['role_key'])
                with np.load(bound(f['roles']), allow_pickle=False) as a:
                    if 'role_boundary_uncertain' in a:
                        uncertain = a['role_boundary_uncertain']
                    else:
                        edge = np.zeros(m.shape, bool)
                        edge[1:] |= (roles[1:] != roles[:-1]) & (roles[1:] > 0) & (roles[:-1] > 0)
                        edge[:,1:] |= (roles[:,1:] != roles[:,:-1]) & (roles[:,1:] > 0) & (roles[:,:-1] > 0)
                        radius = int(profile['sources'][row['id']]['role_boundary_radius_m'] / 25)
                        y, x = np.mgrid[-radius:radius+1, -radius:radius+1]
                        uncertain = binary_dilation(edge, structure=(x*x + y*y <= radius*radius))
                for code in np.unique(roles[m]):
                    pure = valid.copy()
                    for selection in pieces:
                        pure &= (roles[selection] == code) & ~uncertain[selection]
                    masks['role_' + str(code)] = pure
            assert set(masks) == set(d['roles'])
            for role, mask in masks.items():
                measured = d['roles'][role]
                assert measured['target_cells'] == int(mask.sum())
                assert measured['area_km2'] == int(mask.sum()) / 400
                for lag, axes in measured['lags'].items():
                    steps = int(lag) // 50
                    for axis, name in ((1, 'grid_x'), (0, 'grid_y')):
                        shape = list(mask.shape)
                        shape[axis] -= steps
                        span = np.ones(shape, bool)
                        for offset in range(steps + 1):
                            selection = [slice(None)] * 2
                            selection[axis] = slice(offset, offset + shape[axis])
                            span &= mask[tuple(selection)]
                        first, last = [slice(None)]*2, [slice(None)]*2
                        first[axis], last[axis] = slice(None, -steps), slice(steps, None)
                        values = (mean[tuple(last)] - mean[tuple(first)])[span]
                        assert axes[name]['pairs'] == values.size
                        for key, data in (('signed_difference_p05_p50_p95_m', values), ('absolute_difference_p05_p50_p95_m', np.abs(values))):
                            if data.size:
                                np.testing.assert_allclose(axes[name][key], np.quantile(data, [.05,.5,.95]), rtol=0, atol=1e-12)
                            else:
                                assert axes[name][key] is None
                        verified_distributions += 2
            total_cells += int(m.sum())
            verified_frames += 1
    assert len(report['sources']) == 8 and verified_frames == 9
    assert not report['full_terrain_production_qualified'] and report['source_cells_changed'] == 0
    args.out.mkdir()
    result = dict(passed=True, qualification_sha256=sha(args.qualification),
                  verified_sources=len(report['sources']), verified_frames=verified_frames,
                  verified_distributions=verified_distributions, eligible_source_cells=total_cells,
                  checked_hashes=len(identities), terrain_pins_and_gates_unchanged=True)
    (args.out / 'REPORT.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
