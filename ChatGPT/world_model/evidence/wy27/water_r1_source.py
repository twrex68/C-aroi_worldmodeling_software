"""Publish bounded Saral–Carrand wet-bed strips through the district carver."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

from world_model.district_carver import execute
from world_model.obligations import declared


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'xp27'))
from current_inputs import BOX, verify_inputs


# Global 50 m station indices increase from Saral to Carrand. Each selection
# includes its last measured cross section. The two signed lake contacts are
# sampled separately from the broad reach and the narrow reach.
CASES = {
    'saral_end': (0, 3),
    'broad_outer': (2966, 3047),
    'broad_inner': (2986, 3027),
    'narrow_outer': (16364, 16445),
    'narrow_inner': (16384, 16425),
    'carrand_end': (34353, 34356),
}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def request(first, stop):
    return {'schema': 'district-carver-lp-waterway-v1', 'waterway': 'saral_carrand',
            'station_cells': [first, stop]}


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('root', 'work', 'out'):
        parser.add_argument('--' + key, type=Path, required=True)
    return parser.parse_args()


class InterruptedAfterBlob(Exception):
    pass


def stop_after_blob(phase):
    if phase == 'blob_published':
        raise InterruptedAfterBlob(phase)


def build(args):
    native = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=native)
    verify_inputs()
    records = []
    for order, names in (('forward', list(CASES)), ('reverse', list(reversed(CASES)))):
        for name in names:
            selection = request(*CASES[name])
            path = args.work / (name + '.json')
            if not path.exists():
                write_json(path, selection)
            destination = args.out / order / name
            # Leave the last reverse publication for a fresh supervised worker.
            interrupted = order == 'reverse' and name == 'saral_end'
            if interrupted:
                try:
                    execute(path, native, destination, on_phase=stop_after_blob)
                except InterruptedAfterBlob:
                    pass
                else:
                    raise AssertionError('Checkpoint interruption did not occur')
                journal = destination / 'journal'
                orphan, = (journal / 'blobs').glob('*.bin')
                assert not list(journal.glob('commit-*.json'))
                assert hashlib.sha256(orphan.read_bytes()).hexdigest() == orphan.stem
            else:
                execute(path, native, destination)
                assert (destination / 'journal/commit-000001.json').is_file()
            records.append({'order': order, 'case': name, 'request': selection,
                            'interrupted_after_blob': interrupted})
    write_json(args.out / 'BUILD.json', {'records': records, 'process_id': os.getpid()})


if __name__ == '__main__':
    args = parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    try:
        build(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
