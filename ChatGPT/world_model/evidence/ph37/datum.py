"""Rebuild quantitative LP-1 regional support around the selected lone and signed hills."""

import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from cearoi_metric_v1 import plains_height_m
from cearoi_native_geom_v1 import NativeTransform
from world_model.evidence.hm33.survey import global_coast
from world_model.evidence.ph37.rough import regional_lift
from world_model.evidence.ro28.region import RANGES, ROUGH, km, source_summits, sphere
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_district_window import INPUTS, RF
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
UPLIFT_TABLE = RF + 'uplift_field_20260927_v2_lp/lp_uplift_table.json'
ROUGH_SHA = 'e056cb2f39581ef7ebf73806836558e829b36164dddd58f8bb2baaa47196cffb'
RANGES_SHA = 'b0f9699de29fa4acbe51992a20bccb1acf743b8f7fb07ea2271bac5846a670eb'


def main(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0,0,7572,8192], root=root)
    policy = load_json(POLICY)
    store = Path(policy['destination'])
    survey = load_json(HERE/'bind_r1/out/SURVEY.json')
    source = store / survey['restart']
    assert file_identity(source) == survey['geography']
    with np.load(source) as f:
        box=f['bbox']; step=f['step_km']; dry=f['dry']; stamp=f['stamp']; rough=f['rough']; peak=f['peak_yx']
    wide = np.r_[box[:2] - np.ceil(530. / step).astype(int), box[2:] + np.ceil(530. / step).astype(int)]
    declared.require_inside('lp', wide.tolist(), root=root)
    selector = np.s_[wide[0]:wide[2], wide[1]:wide[3]]
    roi_a = box[:2] - wide[:2]
    roi_b = box[2:] - wide[:2]
    roi = np.s_[roi_a[0]:roi_b[0], roi_a[1]:roi_b[1]]
    tr = NativeTransform.from_json(root / TRANSFORM)
    checked_sha(root / TRANSFORM, TRANSFORM_SHA)
    part = root / INPUTS['partition'][0]
    checked_sha(part, INPUTS['partition'][1])
    with np.load(part) as f:
        classes = f['cls']; lakes = f['lake_id']
    labeling, _ = nd.label((classes <= 1) & (lakes == 0))
    ocean = labeling == np.bincount(labeling.ravel())[1:].argmax() + 1
    coast_tree = cKDTree(sphere(tr, *global_coast(ocean).T))
    klass = classes[selector].copy()
    del classes, lakes, labeling, ocean
    rr, cc = np.indices(klass.shape) + wide[:2, None, None]
    coast = km(coast_tree.query(sphere(tr, rr, cc))[0])
    base = plains_height_m(coast)*np.minimum(1., coast / 90.)
    checked_sha(root / RANGES, RANGES_SHA)
    with np.load(root / RANGES) as f:
        raw = f['lone_mnt'] | f['amb_mnt']
        ranges = f['range_id'][selector].copy()
    labels,_ = nd.label(raw, structure=np.ones((3,3)))
    area = np.bincount(labels.ravel())
    local_lones = labels[selector].copy()
    del labels, raw
    sources,_ = source_summits(root, tr, wide, local_lones, area, klass, base, ranges, step)
    sources[~np.isin(klass, [5, 6])] = np.nan
    sources[local_lones == 133] = survey['control']['peak_target_m']
    checked_sha(root / ROUGH, ROUGH_SHA)
    with np.load(root / ROUGH) as f:
        mask = f['region_id'][selector].copy()
        membership = f['region_m'][selector].copy()
    membership[mask != 1] = 0.
    assert np.array_equal(mask[roi], rough)
    table = load_json(root / UPLIFT_TABLE)
    reference = next(row for row in table['uplands_v9']['regions_v16']['regions'] if row['region'] == 'LP-1')
    assert reference['index'] == 1 and reference['tilt'] is None
    amplitude = regional_lift(base, sources, membership, step, table['lone_reach_km'])[roi].copy()
    footprint_depth = nd.distance_transform_edt(stamp, sampling=step) - nd.distance_transform_edt(~stamp, sampling=step)
    position = np.argwhere(stamp)*step
    vals, dirs = np.linalg.eigh(np.cov(position, rowvar=False))
    axes = (2. * np.sqrt(vals[::-1])).tolist()
    tilt = float(np.arctan2(dirs[1, -1], dirs[0,-1]))
    p = tuple(peak - box[:2])
    approx_base = float(base[roi][p] + .35 * amplitude[p])
    assert approx_base < survey['control']['peak_target_m'] and amplitude[p] > 0.
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp = Path(folder)
        packet = tmp / 'datum.npz'
        np.savez_compressed(packet, bbox=box, uplift_amplitude=amplitude, stamp_signed_depth=footprint_depth,
                            axes_km=axes, bearing_rad=tilt)
        ident = file_identity(packet)
        name = f'restart/hill-country/19-58-and-19-59-{ident["sha256"][:12]}/regional-datum.npz'
        proof = publish(store, f'lp-d111-paired-hills-rough-datum-{ident["sha256"][:12]}', {name:(packet, ident)},
                        dict(geography=survey['geography'], summit_support=400., averaging_km=60., lp1='R102-1'), policy, tmp)
    write(args.out / 'DATUM.json', dict(status='PASS', restart=name, file=ident, release=proof,
          lp1_membership=ROUGH_SHA, envelope_smoothing_km=60., height_fractions=[.35,.55], peak=survey['control'],
          rough_ground_amplitude_m=np.percentile(amplitude[dry & (rough==1)],[0,10,50,90,100]).tolist(),
          lp1_base_near_peak_m=approx_base, approximate_prominence_m=survey['control']['peak_target_m']-approx_base,
          axes_km=axes, bearing_rad=tilt))


if __name__ == '__main__':
    dispatch(main)
