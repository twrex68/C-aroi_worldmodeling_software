"""Inspect approved datum-control extent before whole-group source carry."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays


def bbox(mask):
    y, x = np.nonzero(mask)
    return [int(y.min()), int(y.max()+1), int(x.min()), int(x.max()+1)] if len(y) else None


def worker(report, profile):
    cfg = load_json(profile)
    for key, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], key
    with np.load(ROOT/cfg['inputs']['regional_support']['path'], allow_pickle=False) as f:
        shape = tuple(map(int, f['native_shape'])); origin = tuple(map(int, f['native_origin_yx']))
        coarse = f['coarse_plain_datum_m']; baseline = f['coarse_reference_base_m']
    raw = np.load(ROOT/cfg['inputs']['raise_mask']['path'], mmap_mode='r', allow_pickle=False)
    raised = np.zeros(shape, bool); raised[30:] = raw[:, 12:2772]
    b = bbox(raised); global_b = [b[0]+origin[0], b[1]+origin[0], b[2]+origin[1], b[3]+origin[1]]
    # Record potential support truncated by the historical regional crop; do
    # not silently extrapolate the datum or expand the author's raise mask.
    distances = [b[0], shape[0]-b[1], b[2], shape[1]-b[3]]
    raw_edges = dict(left=int(np.count_nonzero(raw[:, :12])), right=int(np.count_nonzero(raw[:, 2772:])))
    calibration = read(cfg['inputs']['calibration']); c = arrays(calibration['payload'])
    idx = c['native_plain_index']; y, x = np.divmod(idx, shape[1])
    control_box = [int(y.min()+origin[0]), int(y.max()+origin[0]+1), int(x.min()+origin[1]), int(x.max()+origin[1]+1)]
    checks = dict(regional_geometry_matches_calibration=calibration['bbox'] == [origin[0], origin[0]+shape[0], origin[1], origin[1]+shape[1]],
                  raw_mask_embedding_shape=raw.shape[0]+30 == shape[0] and raw[:, 12:2772].shape[1] == shape[1],
                  calibrated_indices_inside_crop=bool(np.all((idx >= 0) & (idx < np.prod(shape)))),
                  coarse_and_reference_shapes_match=coarse.shape == baseline.shape)
    out = report.parent/'CARRAND_CARRY_EXTENT_v1.json'
    write_new_json(out, dict(passed=all(checks.values()), inputs=cfg['inputs'], checks=checks,
        native_origin_yx=list(origin), native_shape=list(shape), coarse_shape=list(coarse.shape),
        original_raise_mask_shape=list(raw.shape), raised_cells=int(raised.sum()), raised_local_bbox=b, raised_native_bbox=global_b,
        raised_clearance_to_regional_edges_cells=distances, transition_radius_cells=32,
        truncated_transition_directions=[name for name, d in zip(('north', 'south', 'west', 'east'), distances) if d < 32],
        raised_cells_in_omitted_original_mask_columns=raw_edges,
        calibration_cells=len(idx), genuine_plain_controls=int(c['genuine_plain_control'].sum()), calibrated_native_bbox=control_box,
        scope='Read-only extent audit. A support-edge finding is not permission to expand geography or silently claim complete current datum carry.'))
    write_new_json(report, dict(passed=all(checks.values()), checks=checks, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
