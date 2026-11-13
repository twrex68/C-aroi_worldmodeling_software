"""Verify saved registration using forward geometry and direct source census.

REUSE CHECK: same pinned source assets and established geometry v3; no import
of the registration producer. Full JSON parsing independently checks the
streamed S13 inventory. Direct spherical arithmetic checks reported distances.
"""
from pathlib import Path
import argparse
import hashlib
import json
import math
import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import cearoi_metric_v1 as M

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def distance(a, b):
    def unit(p):
        lat, lon = np.radians(p)
        return np.array([np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)])
    u, v = unit(a), unit(b)
    return M.RADIUS_KM * np.arctan2(np.linalg.norm(np.cross(u, v)), np.dot(u, v))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', type=Path, required=True)
    a = ap.parse_args(); a.out.mkdir(exist_ok=False)
    rp = B / 'rur12/register_r1/out/REGISTRATION.json'; r = read(rp)
    for item in r['inputs'].values():
        assert sha(R/item['path']) == item['sha256']
    for rel, expected in r['source_hashes'].items():
        assert sha(R/rel) == expected
    g = G.sheet_geom('lp'); f = r['frame']; h, w = f['H'], f['W']
    anchor = r['anchor']; receiving = r['receiving']
    assert np.allclose(g.latlon(*anchor['native_yx']), anchor['lat_lon'], atol=1e-10, rtol=0)
    assert np.allclose(g.latlon(*receiving['terminal_native_yx']), receiving['terminal_lat_lon'], atol=1e-10, rtol=0)
    direct = lambda yx: [f['lat_n']-(yx[0]+.5)*f['dlat_deg'], f['lon_w']+(yx[1]+.5)*f['dlon_deg']]
    assert np.allclose(direct(anchor['fine_yx']), anchor['lat_lon'], atol=1e-10, rtol=0)
    assert np.allclose(direct(receiving['terminal_fine_yx']), receiving['terminal_lat_lon'], atol=1e-10, rtol=0)
    cut_latlon = g.latlon(*anchor['parent_basin_cut_native_yx'])
    assert math.isclose(distance(anchor['lat_lon'], cut_latlon), anchor['anchor_to_parent_cut_km'], abs_tol=1e-8)
    assert math.isclose(distance(anchor['lat_lon'], receiving['terminal_lat_lon']), receiving['anchor_to_terminal_km'], abs_tol=1e-8)
    assert not (-.5 <= receiving['terminal_fine_yx'][0] <= h-.5 and -.5 <= receiving['terminal_fine_yx'][1] <= w-.5)
    with np.load(R/r['inputs']['support']['path'], allow_pickle=False) as d:
        assert float(d['baseline_m'][tuple(anchor['fine_yx'])]) == anchor['retained_height_m'] == anchor['accepted_height_m']
        for k, n in r['saved_mask_counts'].items():
            assert int(d[k].sum()) == n
    with np.load(R/r['inputs']['geography']['path'], allow_pickle=False) as d:
        oy, ox = d['origin_yx']; y0, y1, x0, x1 = r['extent']['native_stencil_bbox_yxyx']
        for key, expected in r['native_control_census'].items():
            values = d[key][y0-oy:y1-oy, x0-ox:x1-ox].ravel().tolist()
            actual = {str(v): values.count(v) for v in set(values)}
            assert actual == expected, key
    # Read the full source JSON through the standard parser, independently of
    # the producer's streaming boundary detection.
    fjord = read(R/r['inputs']['fjord']['path']); fs = fjord['features']
    assert len(fs) == r['authored_screen']['fjord_feature_count']
    y_min, y_max, x_min, x_max = math.inf, -math.inf, math.inf, -math.inf
    for feature in fs:
        pts = feature['centreline_native']
        for pt in pts:
            y_min = min(y_min, pt['y']); y_max = max(y_max, pt['y'])
            x_min = min(x_min, pt['x']); x_max = max(x_max, pt['x'])
    assert [y_min, y_max, x_min, x_max] == r['authored_screen']['feature_coordinate_bbox_yxyx']
    assert y_max + 50/min(g.step_at(*anchor['native_yx'])) < y0
    partition = next(R/p for p in r['source_hashes'] if p.endswith('lp_partition.npz'))
    with np.load(partition, allow_pickle=False) as d:
        absent = [k for k in r['missing_native_fields'] if k.removeprefix('partition_') not in d.files]
    assert absent == r['missing_native_fields']
    lat0 = f['lat_n']-.5*f['dlat_deg']; lat1 = f['lat_n']-(h-.5)*f['dlat_deg']
    dx = M.KM_PER_DEG*f['dlon_deg']*1000*np.cos(np.radians([lat0, lat1]))
    assert np.allclose(sorted(dx), r['scaling']['cardinal_dx_m'], atol=1e-5, rtol=0)
    dy = M.KM_PER_DEG*f['dlat_deg']*1000
    assert np.allclose([dy, dy], r['scaling']['cardinal_dy_m'], atol=1e-5, rtol=0)
    assert r['scaling']['float32_field_bytes'] == 4*h*w
    report = dict(verification_passed=True, registration_sha256=sha(rp),
        verified=['input identities', 'native and fine forward coordinates', 'spherical distances',
            'retained anchor', 'saved masks', 'direct native control census', 'independent full S13 parse',
            'metric from spherical row latitudes', 'shore outside frame'],
        unavailable_partition_fields=absent, s13_top_level_keys=list(fjord),
        no_unsupported_absence_claim=True, no_terrain_or_layout=True,
        limitation='Absent optional fields remain unavailable, not evidence that their features do not exist.')
    (a.out/'VERIFICATION.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
