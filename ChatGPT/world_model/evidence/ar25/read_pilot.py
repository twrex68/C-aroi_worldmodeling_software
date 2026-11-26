"""Read the pinned attempt 26 artifacts in an owned, spatially declared job."""
import argparse
import os
from pathlib import Path

from world_model.obligations import declared
from world_model.tools.check_attempt26_rulings import PILOT_BBOX, main


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    data_root = Path(os.environ.get('CEAROI_ROOT', args.root)).resolve(strict=True)
    declared.require_inside('lp', PILOT_BBOX, root=data_root)
    raise SystemExit(main(['--root', str(data_root), '--out', str(args.out / 'RULINGS.json')]))
