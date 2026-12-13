"""Survey connected native salt water around the southeastern sill at regional scale."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_edt, label
from world_model.obligations import declared
from world_model.safe_io import load_json
from survey import EV, wet_at


def main(output):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, 7572, 8192], root=data)
    store = Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    along = np.arange(-500000, 850001, 2000)
    across = np.arange(-600000, 600001, 2000)
    s, c = np.meshgrid(along, across)
    wet, _ = wet_at(data, store, s, c)
    owners, _ = label(wet)
    i, j = int(np.where(across == 0)[0][0]), int(np.where(along == 0)[0][0])
    marine = owners == owners[i,j]
    clear = distance_transform_edt(np.pad(marine, 1))[1:-1,1:-1]*2000 - 1000
    symbols = []
    for y in range(0, len(across), 10):
        row = ''.join('X' if y == i and x == j else '#' if not marine[y,x] else
                      'O' if clear[y,x] >= 120000 else '+' if clear[y,x] >= 50000 else
                      '.' if clear[y,x] >= 15000 else ' ' for x in range(0, len(along), 10))
        symbols.append(f'{across[y]//1000:>4} {row}')
    printout = 'along -500 to +850 km, 20 km per character. Cross label in km. X at 0.\n' + '\n'.join(symbols)
    (output/'MARINE.txt').write_text(printout, encoding='utf-8')
    np.savez_compressed(output/'REGION.npz', along=along, across=across, ocean=marine, clearance=clear)
    print(printout)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    a, _ = p.parse_known_args()
    a.out.mkdir(parents=True, exist_ok=True)
    try:
        main(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
