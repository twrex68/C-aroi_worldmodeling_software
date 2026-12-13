"""Area-equivalent sample counts and dry-land dispatch extents for an unrotated LP sheet."""
import math
import argparse
import json
from pathlib import Path

import numpy as np

from .contracts import ContractError


def row_areas_km2(transform, radius_km):
    """Exact area on a sphere between a registered pixel's two bounding parallels."""
    h, w = map(int, transform.source)
    lat, west = transform.latlon(np.arange(h + 1) - 0.5, -0.5)
    far_lat, east = transform.latlon(np.arange(h + 1) - 0.5, w - 0.5)
    width = np.mod(east - west, 360.)
    if (not np.allclose(lat, far_lat, atol=1e-9, rtol=0) or
            not np.allclose(west, west[0], atol=1e-9, rtol=0) or
            not np.allclose(width, width[0], atol=1e-9, rtol=0) or
            np.any(np.diff(lat) >= 0) or not 0 < width[0] <= 180):
        raise ContractError('LP area calculation requires north-up geographic registration')
    return (radius_km**2 * math.radians(float(width[0]) / w) *
            -np.diff(np.sin(np.deg2rad(lat))))


def land_work_windows(dry, areas, block_px):
    """Native build extents. Clipping the last block row/column preserves edge islands."""
    h, w = dry.shape
    if dry.dtype != bool or np.shape(areas) != (h,) or block_px <= 0:
        raise ContractError('Unexpected native footprint geometry')
    for top in range(0, h, block_px):
        bottom = min(h, top + block_px)
        for left in range(0, w, block_px):
            right = min(w, left + block_px)
            rows = np.count_nonzero(dry[top:bottom,left:right], axis=1)
            count = int(rows.sum())
            if count:
                yield ([top, left, bottom, right], count, float(rows @ areas[top:bottom]))


def storage_scenario(area_km2, spacing_m, bytes_per_cell):
    if not (area_km2 >= 0 and spacing_m > 0 and bytes_per_cell > 0):
        raise ValueError('Invalid footprint, spacing or storage rate')
    equivalent_cells = area_km2 * (1000. / spacing_m)**2
    return math.ceil(equivalent_cells * bytes_per_cell)


def district_binding_request(inventory, block):
    """Translate a covered dispatch address into the existing public binding request."""
    if inventory.get('schema') != 'lp-native-dry-work-windows-v1' or inventory.get('metric_spacing_m') != 50:
        raise ContractError('Expected the 50 m LP native dry-land inventory')
    for row in inventory['windows']:
        if block == row['block']:
            return dict(schema='district-carver-lp-bindings-v1', operation='bind', native_bbox=row['bbox_yx'])
    raise ContractError('Block not present in the native dry-terrain coverage: ' + block)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Print the LP district binding request for a covered block.')
    parser.add_argument('inventory', type=Path)
    parser.add_argument('block', help='Native row/column, e.g. 24/74')
    args = parser.parse_args()
    print(json.dumps(district_binding_request(json.loads(args.inventory.read_bytes()), args.block)))
