"""Read the repaired place locators and check them against archived native source fields."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
OBL = HERE.parent / 'world_model/obligations'
sys.path.insert(0, str(OBL))
from registry_lib import Registry, parse_place


def verify(root):
    reg = Registry(root)
    rows = {o['obligation_id']: o for o in reg.rows}
    facts, masks = {}, {}
    for name, oid in [('Eversummer Islands', 'OBL-R108-3'), ('Farhold Islands', 'OBL-R123-3'),
                      ('Isles of Fain', None), ('LP-ISL-097', 'OBL-R44-2')]:
        loc = parse_place(reg, name)[0]['locator']
        mask = reg.locator_mask(loc)
        count = int(mask.sum())
        if count != sum(i['pixels'] for i in loc['islands']) or (oid and loc != rows[oid]['locator']):
            raise ValueError('area or locator mismatch: ' + name)
        masks[name] = mask
        facts[name] = dict(lp_native_dry_cells=count, members=len(loc['islands']))
    moved = masks['LP-ISL-097']
    if np.any(moved & masks['Farhold Islands']) or not np.array_equal(moved, moved & masks['Isles of Fain']):
        raise ValueError('the November island correction failed')
    ice = rows['OBL-R33-1']
    loc = ice['locator']
    blocks = reg.load(loc['path'])
    cold = np.isin(blocks['instance'], loc['values']) & (np.abs(blocks['lat_blk']) > 55)
    with np.load(root / ice['named_artifacts'][-1]) as control:
        selected = control['glacial'] > 0
    designated = blocks['instance'] == 38
    if np.any(selected & ~cold) or not np.array_equal(cold & designated, selected & designated):
        raise ValueError('R33 designated coverage or eligibility differs from source')
    denominator = blocks['area_blk_km2'][cold].sum(dtype='float64')
    numerator = blocks['area_blk_km2'][selected].sum(dtype='float64')
    share = numerator / denominator
    eligible_cells = int(reg.locator_mask(loc).sum())
    if round(share, 4) != 0.5067 or eligible_cells != int(cold.sum()) * loc['block_px'] ** 2:
        raise ValueError('R33 area or locator differs from archived result')
    facts['cold LP D13'] = dict(eligible_blocks=int(cold.sum()), selected_blocks=int(selected.sum()),
                                eligible_native_cells=eligible_cells, eligible_km2=float(denominator),
                                selected_share=float(share))
    for path in ['REGISTRY.json', 'REGISTRY.csv', 'CROSSWALK.json']:
        facts[path] = hashlib.sha256((OBL / path).read_bytes()).hexdigest()
    return facts


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_root', type=Path)
    parser.add_argument('--save', action='store_true')
    args = parser.parse_args()
    result = json.dumps(verify(args.data_root), indent=2) + '\n'
    if args.save:
        (HERE / 'NATIVE_REGISTRY_CHECK.json').write_text(result, encoding='utf8')
    print(result, end='')
