"""Stream the complete registered raise transition, without crop-created edges."""
import zipfile
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_registered_datum_v1 import RegionalDatum, registered


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    reader = RegionalDatum(read(cfg['inputs']['binding'])); b = reader.mask_box; radius = reader.radius
    box = [b[0]-radius, b[1]+radius, b[2]-radius, b[3]+radius]
    shape = (box[1]-box[0], box[3]-box[2]); dest = report.parent/'CARRAND_REGISTERED_BLEND_v1.npz'
    counts = dict(raised=0, transition=0, zero=0, outside_old_crop_active=0, original_mask_outside_old_crop=0)
    old = [reader.origin[0], reader.origin[0]+reader.shape[0], reader.origin[1], reader.origin[1]+reader.shape[1]]
    checks = {}; edge_max = 0.
    with zipfile.ZipFile(dest, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        with archive.open('blend_weight.npy', 'w', force_zip64=True) as f:
            np.lib.format.write_array_header_1_0(f, dict(descr='<f4', fortran_order=False, shape=shape))
            for y in range(box[0], box[1], 32):
                part = [y, min(y+32, box[1]), box[2], box[3]]
                blend = reader.blend(part); mask = registered(reader.mask, reader.mask_origin, part)
                yy, xx = np.ogrid[part[0]:part[1], part[2]:part[3]]
                outside = (yy < old[0]) | (yy >= old[1]) | (xx < old[2]) | (xx >= old[3])
                assert np.all(blend[mask] == 1.) and np.isfinite(blend).all()
                counts['raised'] += int(mask.sum()); counts['transition'] += int(((blend > 0) & ~mask).sum())
                counts['zero'] += int((blend == 0).sum()); counts['outside_old_crop_active'] += int(((blend > 0) & outside).sum())
                counts['original_mask_outside_old_crop'] += int((mask & outside).sum())
                edge_max = max(edge_max, float(blend[:, 0].max()), float(blend[:, -1].max()))
                if y == box[0]: edge_max = max(edge_max, float(blend[0].max()))
                if part[1] == box[1]: edge_max = max(edge_max, float(blend[-1].max()))
                f.write(blend.astype('<f4', copy=False).tobytes())
    prior = read(cfg['inputs']['prior_contact_support'])
    for row in prior['domains']:
        out = reader.rectangle(row['bbox']); witness = arrays(row['payload'])
        for key in out:
            checks[row['id']+'_'+key+'_unchanged'] = bool(np.array_equal(out[key], witness[key]))
    checks['full_original_mask_retained'] = counts['raised'] == int(reader.mask.sum())
    checks['previously_omitted_mask_restored'] = counts['original_mask_outside_old_crop'] == 7431
    checks['full_support_partition'] = sum(counts[k] for k in ('raised', 'transition', 'zero')) == int(np.prod(shape))
    # Last included row/column is one cell within the half-open 32-cell border,
    # so it can carry a tiny positive value; the next external row is zero.
    external = [[box[0]-1, box[0], box[2], box[3]], [box[1], box[1]+1, box[2], box[3]],
                [box[0], box[1], box[2]-1, box[2]], [box[0], box[1], box[3], box[3]+1]]
    checks['outside_complete_support_zero'] = all(not reader.blend(p).any() for p in external)
    assert all(checks.values()), checks
    out = report.parent/'CARRAND_REGISTERED_BLEND_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_bbox=box, native_shape=shape,
        radius_native_cells=radius, counts=counts, saved_outer_edge_maximum=edge_max,
        coarse_outside_rule='Existing bilinear sample mode nearest; exact native controls take priority with unchanged 32-cell residual taper.',
        payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='Complete registered raise-mask transition. This is datum support, not a terrain height or land/water eligibility mask. Current lake controls remain distinct; no land growth or carving run.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
