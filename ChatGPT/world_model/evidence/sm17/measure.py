"""Support repair on existing local source data, no terrain construction.

REUSE CHECK: searched code_inventory.csv, generation registry, modeling scripts
and world_model for valley-floor/shape/support. Extend reference_use.py's shared
support and the nf15/calibrate.py measurement through its new shape_descriptors.
Those historical scripts retain their old outputs/code. Reuse their exact source
frames, old maximum-eligibility core selection and scalar definitions here.
ri16/lift_saved.py supplies saved-verifier provenance, not a new real solve.
No new source admission, arrays, plates, reference thresholds or terrain forms.
The file is an evidence worker for the existing owned_process_v3, not a runner.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
import traceback

import numpy as np
from world_model import reference_use


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser()
    for name in ('root', 'work', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.work.mkdir()
    args.out.mkdir()
    inputs = {}

    def bind(relative, expected=None):
        path = (args.root/relative).resolve()
        path.relative_to(args.root.resolve())
        key = path.relative_to(args.root).as_posix()
        if key not in inputs:
            inputs[key] = dict(sha256=digest(path), bytes=path.stat().st_size)
        if expected is not None and inputs[key]['sha256'] != expected:
            raise ValueError('Saved input identity differs: ' + key)
        return path

    def save(name, value):
        with (args.out/name).open('x', encoding='utf-8') as stream:
            json.dump(value, stream, indent=2, allow_nan=False)
            stream.write('\n')

    started = time.perf_counter()
    try:
        config = read(bind(Path(__file__).with_name('CONFIG.json')))
        assert config['constructor_calls_authorized'] == 0 and not config['terrain_arrays_written']
        bind(Path(__file__))
        bind(Path(reference_use.__file__))
        bank = read(bind(config['bank']))
        legacy = read(bind(config['legacy_shapes']))
        profiles = read(bind(config['legacy_profiles']))
        verifier = read(bind(config['saved_verifier']))
        fixture = read(bind(config['historical_fixture_config']))
        border = config['fixture_crop_each_edge_cells']
        h, w = fixture['frame']['H']-2*border, fixture['frame']['W']-2*border
        results = {}
        for name in config['sources']:
            source = bank['sources'][name]
            frame = source['frames'][0]['frame']
            hp = bind(frame['source']['path'], frame['source']['sha256'])
            mp = bind(frame['mask']['path'], frame['mask']['sha256'])
            transform = frame['transform']
            if transform[1] != 0 or transform[3] != 0 or abs(transform[0]) != abs(transform[4]):
                raise ValueError('This retained source needs an explicit metric-grid conversion')
            with np.load(hp, allow_pickle=False) as data:
                z = data[frame['height_key']]
            with np.load(mp, allow_pickle=False) as data:
                eligible = data[frame['mask_key']].astype(bool)
            means, masks, metadata = reference_use._comparison_support(
                z, eligible, float(abs(transform[0])), source['consumer_contract'],
                target_spacing_m=config['target_spacing_m'])
            good = masks[config['role']]
            if good.shape[0] < h or good.shape[1] < w:
                raise ValueError('Retained frame smaller than the fixed historical window')
            integral = np.pad(np.cumsum(np.cumsum(good, axis=0), axis=1), ((1, 0), (1, 0)))
            counts = integral[h:, w:] - integral[:-h, w:] - integral[h:, :-w] + integral[:-h, :-w]
            row, col = (int(v) for v in np.unravel_index(int(np.argmax(counts)), counts.shape))
            core = (row, col, h, w)
            old = legacy['earth'][name]
            if abs(float(counts[row, col]/(h*w))-old['eligible_share']) > 1.e-12:
                raise AssertionError('Historical window eligibility not reproduced: ' + name)
            measured = reference_use.shape_descriptors(means, good, config['target_spacing_m'],
                                                       core=core, role=config['role'])
            # Independent union-footprint oracle: at 50 m, the composed stencil
            # is [-150,+149] on both axes. Rectangular sums do not reuse filters.
            if config['target_spacing_m'] != 50:
                raise ValueError('This evidence oracle is pinned to the historical 50 m grid')
            padded = np.pad(good.astype(np.int32), ((150, 149), (150, 149)))
            summed = np.pad(padded.cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))
            footprint = (summed[300:, 300:]-summed[:-300, 300:]
                         -summed[300:, :-300]+summed[:-300, :-300]) == 90000
            direct_count = int(footprint[row:row+h, col:col+w].sum())
            if direct_count != measured['support']['complete_floor_cells']:
                raise AssertionError('Independent filter-footprint count differs: ' + name)
            frame_complete_count = int(footprint.sum())
            del padded, summed, footprint
            poisoned = means.copy()
            poisoned[~good] = np.nan
            replay = reference_use.shape_descriptors(poisoned, good, config['target_spacing_m'],
                                                     core=core, role=config['role'])
            if replay != measured:
                raise AssertionError('Excluded target-grid values changed a reported result')
            sl = (slice(row, row+h), slice(col, col+w))
            cropped = reference_use.shape_descriptors(means[sl], good[sl], config['target_spacing_m'],
                                                      role=config['role'])
            old_ratio = old['height_above_floor_p95_m']/old['relief_1km_median_m']
            result = dict(source=name, continent=source['continent'], source_frame=frame,
                role=config['role'], role_core_measured=False, coarsening=metadata,
                selection='Same maximum raw-eligibility core derived from frozen fixture dimensions; original eligibility reproduced',
                eligible_core_share=float(counts[row, col]/(h*w)),
                independent_complete_floor_count=direct_count,
                whole_source_frame_complete_floor_cells=frame_complete_count,
                corrected_with_source_context=measured,
                corrected_after_historical_crop=cropped,
                excluded_target_value_poison_invariant=True,
                historical=dict(shape=old, profile=profiles['earth'][name], top_over_relief=old_ratio),
                changes_include=['Complete filter support', 'Real source context outside the core',
                    'Explicitly supported center population', 'Censored floor-distance quantile'],
                projection_limit='Physical lengths in the retained projected metric grid; no new datum or effective-detail claim')
            save(name + '.json', result)
            results[name] = result
            print(json.dumps(dict(source=name, support=measured['support'], metrics=measured['metrics'])), flush=True)
            del z, eligible, means, masks, good, poisoned, replay, integral, counts
        changed = [key for key, value in inputs.items() if digest(args.root/key) != value['sha256']]
        if changed:
            raise AssertionError('Inputs changed during measurement: ' + repr(changed))
        save('INPUTS.json', dict(files=inputs, unchanged_after=True))
        summaries = {name: dict(support=row['corrected_with_source_context']['support'],
            metrics=row['corrected_with_source_context']['metrics'],
            ratios=row['corrected_with_source_context']['ratios'],
            distance_bounds=row['corrected_with_source_context']['distance_p90_bounds_m'])
            for name, row in results.items()}
        report = dict(schema='shape-support-repair-evidence-v1', passed=True,
            written_utc=datetime.now(timezone.utc).isoformat(), seconds=time.perf_counter()-started,
            sources=summaries, source_count=len(results),
            all_poison_checks_passed=True, inputs_unchanged=True,
            saved_high_block_verifier=dict(path=config['saved_verifier'], regions=verifier['regions'],
                candidate_blob_sha256=verifier['candidate_blob_sha256']),
            terrain_constructor_called=False, terrain_arrays_written=False, source_arrays_written=False,
            new_sources=0, new_qualified_banks=0, review_layouts=0,
            registered_referee_ranges_changed=False, terrain_form_changed=False,
            scientific_acceptance=False,
            interpretation='Missing support stays missing; no five-example target range is inferred from unavailable or differently supported statistics.')
        save('REPORT.json', report)
    except BaseException:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise


if __name__ == '__main__':
    main()
