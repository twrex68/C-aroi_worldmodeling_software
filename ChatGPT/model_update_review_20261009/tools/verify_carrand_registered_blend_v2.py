"""Independently verify every blend cell using nearest original boundary points."""
import zipfile
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    source = read(cfg['inputs']['source']); binding = read(source['inputs']['binding'])
    reg = read(binding['inputs']['registration']); mb = reg['raise_mask_bbox_y0_y1_x0_x1']
    ref = binding['inputs']['raise_mask']; assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    mask = np.load(ROOT/ref['path'], mmap_mode='r', allow_pickle=False)
    # For an outside query, the nearest true cell must be on the four-neighbour
    # perimeter. The tree measures Euclidean distances directly, with no EDT.
    perimeter = mask & ~ndi.binary_erosion(mask, structure=ndi.generate_binary_structure(2, 1), border_value=0)
    py, px = np.nonzero(perimeter); del perimeter
    tree = cKDTree(np.column_stack((py+mb[0], px+mb[2]))); del py, px
    b = source['native_bbox']; payload = source['payload']; assert file_identity(ROOT/payload['path'])['sha256'] == payload['sha256']
    checked = differences = inside_count = transition_count = zero_count = 0; max_error = 0.
    with zipfile.ZipFile(ROOT/payload['path']) as archive, archive.open('blend_weight.npy') as f:
        version = np.lib.format.read_magic(f); assert version == (1, 0); shape, order, dtype = np.lib.format.read_array_header_1_0(f)
        assert not order and dtype == np.dtype('<f4') and shape == tuple(source['native_shape'])
        for y in range(b[0], b[1], 29):
            h = min(29, b[1]-y); data = f.read(h*shape[1]*4)
            got = np.frombuffer(data, dtype=dtype).reshape(h, shape[1])
            yy, xx = np.mgrid[y:y+h, b[2]:b[3]]
            valid = (yy >= mb[0]) & (yy < mb[1]) & (xx >= mb[2]) & (xx < mb[3])
            inside = np.zeros(got.shape, bool); inside[valid] = mask[yy[valid]-mb[0], xx[valid]-mb[2]]
            expected = np.ones(got.shape, np.float32); outside = ~inside
            dist = tree.query(np.column_stack((yy[outside], xx[outside])), workers=1)[0]
            t = np.maximum(1.-dist/32., 0.); expected[outside] = (t*t*(3.-2.*t)).astype(np.float32)
            differences += int(np.count_nonzero(got != expected)); max_error = max(max_error, float(np.max(np.abs(got-expected))))
            checked += got.size; inside_count += int(inside.sum())
            transition_count += int(((got > 0) & ~inside).sum()); zero_count += int((got == 0).sum())
        assert not f.read(1)
    checks = dict(every_saved_cell_checked=checked == int(np.prod(shape)), nearest_boundary_distances_exact=differences == 0,
        complete_registered_mask=inside_count == int(mask.sum()) == source['counts']['raised'],
        transition_count_matches=transition_count == source['counts']['transition'], zero_count_matches=zero_count == source['counts']['zero'],
        support_counts_partition=inside_count+transition_count+zero_count == checked,
        earlier_contact_controls_exact=all(v for k, v in source['checks'].items() if k.endswith('_unchanged')))
    assert all(checks.values()), checks
    out = report.parent/'CARRAND_REGISTERED_BLEND_VERIFIED_v2.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, checked_cells=checked, differences=differences,
        maximum_absolute_difference=max_error, original_raised_cells=inside_count, transition_cells=transition_count,
        scope='Complete saved blend checked against direct KD-tree distances to the original mask perimeter, with a different scan size. No source height or hydrology certification.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
