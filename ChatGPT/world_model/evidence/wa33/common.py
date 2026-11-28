"""Shared immutable controls and argument parsing for northeastern water terrain."""
import argparse
import json
import traceback
from pathlib import Path

from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
POLICY = HERE.parent / 'rg28/EXTERNAL_RETENTION.json'
NATIVE = [0, 0, 7572, 8192]
NET = 'water/24-74/absolute-channel-network.npz'
BASE = 'drainage/northeastern-lake/regional-base.npz'
OLD = 'restart/northeastern-drawn-river/24-74/terrain-controls.npz'
LAKE = 'drainage/northeastern-lake/fine-grades-v1/lake-approaches-50m.npz'
SY, SX = 45, 29


def prior(store, batch, name):
    row = load_json(store / 'releases' / (batch + '.json'))['files'][name]
    if file_identity(store / name) != row:
        raise ValueError('Changed prior terrain control ' + name)
    return store / name


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2) + '\n', encoding='utf-8')


def dispatch(main):
    parser = argparse.ArgumentParser()
    for key in ('work', 'out', 'root'):
        parser.add_argument('--' + key, type=Path, required=True)
    args = parser.parse_args()
    for folder in (args.work, args.out):
        folder.mkdir(parents=True, exist_ok=True)
    try:
        main(args)
    except Exception:
        (args.out / 'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
