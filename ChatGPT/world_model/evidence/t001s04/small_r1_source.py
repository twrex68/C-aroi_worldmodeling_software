"""Read frozen T001A controls and run the two released historical comparisons."""
import argparse
from functools import partial
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch

from world_model.evidence.t001a04 import replay as archived
from world_model.frozen_replay_controls import CASES, MODEL, canonical_bytes, read_control, require
from world_model.obligations import declared
from world_model.harness import replay_release as release
from world_model.obligations.obligations_gate import evaluate
from world_model.safe_io import file_identity, load_json, write_new_json


DISTRICTS = {'LP-E008': 'front', 'LP-E024': 'plain'}


def consumer_input(root, size, record):
    """Reopen the installed companion for this crop. Never take its identity from the receipt alone."""
    request = record.get('declaration')
    require(record.get('schema') == 'obligations-gate-v2' and record.get('input_check_passed') is True
            and record.get('refusals') == [] and isinstance(request, dict)
            and record.get('regions') == request.get('regions')
            and record.get('registry_sha256') == file_identity(MODEL/'obligations/REGISTRY.json')['sha256'],
            'A verified crop-specific obligations record is required')
    control, receipt = read_control(root, size, request)
    require(canonical_bytes(receipt) == canonical_bytes(record.get('replay_input')),
            'Consumer and gate replay input receipts differ')
    return control, receipt


def component_input(control, receipt, district):
    panel = DISTRICTS[district]
    window = control['windows'][panel]
    return dict(case=receipt['case'], control_sha256=receipt['control_sha256'], district=district,
                input_receipt_sha256=sha256(canonical_bytes(receipt)).hexdigest(),
                native_bbox=window['rivers']['native_bbox'], halo_subcells=control['registration'][panel]['halo_subcells'],
                role=control['collision']['contact']['role'] if panel == 'front' else 'detached historical plain',
                river_guide_cells=len(window['rivers']['guide_yx']), fitted_parts=len(window['rivers']['pieces']))


def saved_inputs(folder, control, receipt):
    used = {}
    for district, panel in DISTRICTS.items():
        saved = load_json(folder/(panel.upper()+'.json'))
        expected = component_input(control, receipt, district)
        require(saved['district'] == district and saved.get('replay_input') == expected,
                f'{district} saved comparison refers to a different replay input')
        used[district] = saved['replay_input']
    return used


def dispatch_with_inputs(dispatch, control, receipt, out, jobs, **options):
    """Attach the verified input to each saved component and check it before any restart reuse."""
    expected = {d: component_input(control, receipt, d) for d in jobs}
    def bound_job(district):
        panel, record, extra = jobs[district]()
        return panel, dict(record, replay_input=expected[district]), extra

    def check(saved, district):
        require(canonical_bytes(saved.get('replay_input')) == canonical_bytes(expected[district]),
                f'{district} saved comparison refers to a different replay input')

    if options.get('resume'):
        require((out/'FRONT.json').is_file(), 'Interrupted comparison is missing its saved front receipt')
        for district, panel in DISTRICTS.items():
            path = out/(panel.upper()+'.json')
            require(path.is_file() == path.with_suffix('.npy').is_file(), 'Incomplete saved comparison component')
            if path.exists():
                check(load_json(path), district)
    bound = {d: partial(bound_job, d) for d in jobs}
    panels, records, built = dispatch(out, bound, **options)
    for district, saved in records.items():
        check(saved, district)
    return panels, records, built


def replay(root, work, size):
    record = declared.record()
    require(record.get('execution_held') is False, 'Frozen comparison execution is held')
    archived.check_window(root, size)
    control, receipt = consumer_input(root, size, record)
    # A modified input-only record (even with allowed flipped to true) cannot
    # release this worker. Re-evaluate the normal execution gate, without launching.
    job = work.parent.name
    stem = release.DIRECTORY/(job+'_owner')
    scope = record.get('release', {})
    require(work == release.DIRECTORY/job/'w' and job in release.JOBS
            and Path(os.environ['CEAROI_OBLIGATIONS_RECORD']).resolve() == stem.with_suffix('.obligations.json'),
            'Live gate refuses work outside the released owner')
    actual = load_json(stem.with_suffix('.start.json'))
    command = release.command_for(job)
    require(actual['command'] == command[command.index('--')+1:] and not stem.with_suffix('.result.json').exists(),
            'Live gate refuses comparison without its active owned command')
    ok, current = evaluate(root, record['declaration'], command=command, worker=__file__, job=job,
                           ticket=scope.get('ticket'), round_id=scope.get('round'), report=stem)
    require(ok and current.get('release') == scope and current.get('replay_input') == receipt,
            'Live gate refuses frozen comparison execution: '+str(current['refusals']))
    work.mkdir(exist_ok=True)
    # Use T001A and its frozen preflight, including its checkpoint and PLAIN byte
    # comparisons. Interpose only at the existing component-dispatch boundary.
    previous_path = sys.path.copy()
    sys.path.insert(0, str(archived.ROUND.parent/'jn21'))
    try:
        import preflight
        bound = partial(dispatch_with_inputs, preflight.dispatch_saved, control, receipt)
        with patch.object(preflight, 'dispatch_saved', bound):
            result = archived.replay(root, work, size)
    finally:
        sys.path[:] = previous_path
    require(result['reproduced_npy_sha256'] == receipt['plain_npy_sha256'], 'Frozen PLAIN identity differs')
    observed = {order: saved_inputs(work/(receipt['case']+'_'+order), control, receipt)
                for order in ('forward', 'reverse', 'restart')}
    return dict(historical_comparison=result, replay_input=receipt, dispatch_inputs=observed,
                archived_placement=receipt['archived_front'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--work', type=Path)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--check-input', type=Path, help='Read a gate-only record and print the consumer receipt')
    parser.add_argument('--size', choices=CASES)
    args = parser.parse_args()
    if args.check_input:
        if args.work or args.out or not args.size:
            parser.error('--check-input requires --size and reads only')
        record = load_json(args.check_input)
        require(record.get('allowed') is False and record.get('execution_held') is True,
                'Expected an input-only gate record')
        _, receipt = consumer_input(args.root, args.size, record)
        print(json.dumps(receipt, sort_keys=True))
    else:
        if not args.work or not args.out or args.size:
            parser.error('The owned comparison requires --work and --out')
        size = args.out.parent.name.split('_')[0]
        require(args.out == args.work.parent/'out', 'Owned work and output must be siblings')
        args.out.mkdir(exist_ok=True)
        try:
            result = replay(args.root.resolve(), args.work, size)
        except Exception:
            import traceback
            with (args.out/'FAILURE.txt').open('x', encoding='utf-8') as failure:
                traceback.print_exc(file=failure)
            raise
        write_new_json(args.out/'RESULT.json', result)


if __name__ == '__main__':
    main()
