"""Compare current exact Stage C reader with inherited field outside Carrand tiles.

Diagnostic windows only; equality or difference here never certifies the full sheet.
"""
import numpy as np

from carrand_bounded_job_v1 import ROOT, file_identity, load_json, write_new_json
from launch_carrand_scoped_worker_v5 import bound
from adopt_saral_feature_cuts_v2 import read
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum


BOXES = ((6000, 6032, 6000, 6032), (6000, 6032, 1000, 1032),
         (5000, 5032, 7000, 7032), (3000, 3032, 8000, 8032))


def diff(current, original):
    assert current.shape == original.shape and current.dtype == original.dtype
    different = np.ascontiguousarray(current).view(f'V{current.dtype.itemsize}') != \
                np.ascontiguousarray(original).view(f'V{original.dtype.itemsize}')
    finite = np.isfinite(current) & np.isfinite(original)
    maximum = (float(np.max(np.abs(current[finite].astype(np.float64)
               - original[finite].astype(np.float64)))) if finite.any() else None)
    return dict(bit_differences=int(np.count_nonzero(different)),
                nonfinite_in_either=int(np.count_nonzero(~finite)),
                max_finite_absolute_difference_m=maximum)


def worker(report, profile):
    cfg = load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    inventory = load_json(bound(cfg['inputs']['payload_inventory']))
    background = load_json(bound(cfg['inputs']['background_profile']))
    assert inventory['passed'] and inventory['region_count'] == 126
    source = read(background['inputs']['source_binding'])
    reader = FinalSourceReader(source, background['dy_km'], background['dx_km'])
    datum = RegionalDatum(read(background['inputs']['datum_binding']))
    with np.load(bound(cfg['inputs']['original_field']), allow_pickle=False) as archive:
        inherited_start = archive['z_start']
        inherited_ceiling = archive['ceiling']
    assert inherited_start.shape == inherited_ceiling.shape == tuple(inventory['native_shape'])
    rows = []
    for box in BOXES:
        assert not any(box[0] < r['bbox'][1] and box[1] > r['bbox'][0]
                       and box[2] < r['bbox'][3] and box[3] > r['bbox'][2]
                       for r in inventory['regions'])
        sl = np.s_[box[0]:box[1], box[2]:box[3]]
        current, context = reader.rectangle(box)
        support = datum.rectangle(box)
        start = current['z_start'].astype(np.float32)
        ceiling = current['ceiling'].astype(np.float64)
        rows.append(dict(bbox=box, cells=start.size,
            stage_c_start=diff(start, inherited_start[sl]),
            stage_c_ceiling=diff(ceiling, inherited_ceiling[sl].astype(np.float64)),
            datum_blend_positive_cells=int(np.count_nonzero(support['blend_weight'] > 0)),
            source_context=context))
    dest = report.parent / 'CARRAND_GLOBAL_SOURCE_WINDOWS_v1.json'
    write_new_json(dest, dict(passed=True, inputs=cfg['inputs'], windows=rows,
        total_cells=sum(row['cells'] for row in rows),
        current_stage_c_reader_tested=True, full_sheet_equivalence_proved=False,
        complete_full_sheet_state=False, whole_fits_complete=False,
        scope='Four source-reader diagnostic windows outside the saved region-preparation boxes; no full-sheet or post-carry claim.'))
    write_new_json(report, dict(passed=True,
        control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
