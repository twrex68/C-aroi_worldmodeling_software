"""Replay the historical land-adjacency rule and describe the modern unmatched footprint."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage

from world_model.lp_coastal_dispatch import (
    BLOCK, SHAPE, CoastDispatch, UNRESOLVED, primary_roles,
)
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
RF = 'v3_new_world/modeling/intermediates/rf1/'
STRUCT = np.ones((3, 3), bool)


def histogram(values):
    keys, counts = np.unique(values[values > 0], return_counts=True)
    return {int(key): int(n) for key, n in zip(keys, counts)}


def contacts(stamp, box, dry, district):
    """Native dry pixels on a one-pixel ring around this component that have a recorded block owner."""
    ys, xs = box
    height, width = district.shape
    y, x = np.where(ndimage.binary_dilation(stamp, STRUCT) & ~stamp & dry[box])
    by, bx = (ys.start + y)//BLOCK, (xs.start + x)//BLOCK
    valid = (by < height) & (bx < width)
    return histogram(district[by[valid], bx[valid]])


def neighborhood(slices):
    y, x = slices
    return (slice(max(y.start-1, 0), min(y.stop+1, SHAPE[0])),
            slice(max(x.start-1, 0), min(x.stop+1, SHAPE[1])))


def run(args):
    data = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp', [0, 0, *SHAPE], root=data)
    path = HERE/'bind_r1/out/INDEX.json'
    checks = load_json(HERE/'bind_r1/out/CHECK.json')
    assert file_identity(path)['sha256'] == checks['index_sha256']
    coast = CoastDispatch(path)
    index = coast.index
    assert index['registry_sha256'] == declared.record()['registry_sha256']
    sources = {}

    def load(rel, key):
        src = data/(RF+rel)
        sources[RF+rel] = file_identity(src)['sha256']
        expected = index['source_sha256'].get(RF+rel)
        assert expected is None or sources[RF+rel] == expected
        with np.load(src, allow_pickle=False) as z:
            return z[key]

    old = load('districts_20260920_v7/lp_coverage.npz', 'uncovered')
    old = np.unpackbits(old, count=SHAPE[0]*SHAPE[1]).reshape(SHAPE)
    historic, count = ndimage.label(old, structure=STRUCT, output=np.uint16)
    del old
    assert count == len(index['components']) == 606
    district = load('districts_20260920_v7/lp_districts.npz', 'instance')
    old_dry = load('partition_20260920_v3/lp_partition.npz', 'land_final')
    assert sources[RF+'partition_20260920_v3/lp_partition.npz'] == 'ccd2242cb24586554cd26229d616b0b2669b531e2b4edcb2b972da9d1865f50d'
    known = np.zeros(count+1, np.uint8)
    for i, slices in enumerate(ndimage.find_objects(historic), 1):
        box = neighborhood(slices)
        ring = contacts(historic[box] == i, box, old_dry, district)
        owner = max(ring, key=ring.get) if ring else 0
        assigned = index['components'][str(i)]['assigned_instance']
        assert (f'LP-E{owner:03d}' if owner else None) == assigned
        known[i] = owner
    del old_dry
    current_dis = load('districts_20260920_v9/lp_districts.npz', 'instance')
    assert np.array_equal(district, current_dis)
    del district
    native = load('partition_20260924_v17d_lp/lp_partition.npz', 'cls')
    dry = (native >= 4) & (load('partition_20260924_v17d_lp/lp_partition.npz', 'lake_id') == 0)
    ownerless = np.zeros(SHAPE, bool)
    missing = np.zeros(SHAPE, bool)
    island = np.zeros(SHAPE, np.uint16)
    runtime = Counter()
    missing_classes = Counter()
    for r in index['windows']:
        a, b, c, d = r['bbox_yx']
        box = np.s_[a:c, b:d]
        block = coast.window([a, b, c, d])
        valid = dry[box]
        assert np.array_equal(block['native_class'], np.where(valid, native[box], 0))
        assert np.array_equal(block['component'], np.where(valid, historic[box], 0))
        assert np.array_equal(block['district'], np.where(valid, known[historic[box]], 0))
        roles = primary_roles(block)
        assert np.count_nonzero(roles) == np.count_nonzero(valid)
        runtime.update(histogram(roles))
        missing[box] = roles == UNRESOLVED
        missing_classes.update(histogram(block['native_class'][roles == UNRESOLVED]))
        ownerless[box] = valid
        island[box] = block['island']
    assert int(missing.sum()) == index['totals']['no_district_or_island']
    # Compare both sides of the runtime first/last shared seam for every neighboring pair.
    seam_count = 0
    for y, x in coast.keys:
        if (y, x+1) not in coast.keys:
            continue
        a, b = y*BLOCK, (x+1)*BLOCK
        c = min(a+BLOCK, SHAPE[0])
        samples = coast.window([a, b-1, c, b+1])
        assert np.array_equal(samples['component'], np.where(dry[a:c, b-1:b+1], historic[a:c, b-1:b+1], 0))
        seam_count += 1
    # Sources disagree about the shoreline epoch. Keep all candidate links explicit and separate from owner.
    current, count = ndimage.label(ownerless, structure=STRUCT, output=np.uint16)
    unresolved = []
    evidence = Counter()
    for i, slices in enumerate(ndimage.find_objects(current), 1):
        box = neighborhood(slices)
        stamp = current[box] == i
        unexplained = missing[box] & stamp
        n = int(unexplained.sum())
        if not n:
            continue
        old_components = histogram(historic[box][stamp])
        prior = sorted({int(known[k]) for k in old_components if known[k]})
        ring = contacts(stamp, box, dry, current_dis)
        winners = sorted(k for k, val in ring.items() if val == max(ring.values()))
        islands = histogram(island[box][stamp])
        if len(winners) == 1 and prior == winners:
            kind = 'one_historical_district_and_matching_current_contact_winner'
        elif len(winners) == 1 and not prior:
            kind = 'one_current_contact_winner_only'
        else:
            kind = 'mixed_tied_or_absent_district_evidence'
        evidence[kind] += n
        ys, xs = slices
        unresolved.append(dict(current_component=i, bbox_yx=[ys.start, xs.start, ys.stop, xs.stop],
            remaining_cells=n, diagnostic=kind, historical_districts=prior, district_contact_cells=ring,
            tied_contact_winners=winners, historical_components=old_components, inventory_islands=islands))
    assert sum(evidence.values()) == runtime[UNRESOLVED]
    (args.out/'UNRESOLVED.json').write_text(json.dumps(unresolved, separators=(',', ':'))+'\n', encoding='utf-8')
    yy, xx = np.nonzero(missing)
    positions = np.column_stack((yy, xx, current[yy, xx])).astype(np.uint16)
    np.savez_compressed(args.out/'PENDING_CELLS.npz', native_y_x_component=positions)
    with np.load(args.out/'PENDING_CELLS.npz', allow_pickle=False) as saved:
        copied = saved['native_y_x_component']
        assert np.array_equal(copied, positions)
        assert histogram(copied[:, 2]) == {r['current_component']: r['remaining_cells'] for r in unresolved}
    result = dict(status='PASS', historical_components_reconstructed=len(index['components']),
        current_dry_cells_replayed=sum(runtime.values()), queried_blocks=len(coast.keys), checked_seams=seam_count,
        catalogued_island_primary=runtime[1], recorded_district_primary=runtime[2],
        historic_island_primary=runtime[3], unresolved_primary=runtime[4], unresolved_components=len(unresolved),
        unresolved_class_counts=missing_classes, unresolved_contact_evidence=evidence, additional_inputs=sources,
        pending_positions_sha256=file_identity(args.out/'PENDING_CELLS.npz')['sha256'])
    (args.out/'READBACK.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for option in ('root', 'work', 'out'):
        parser.add_argument('--'+option, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(), encoding='utf-8')
        raise
