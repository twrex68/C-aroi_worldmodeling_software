"""Determine which historical steep plain candidates still have unassigned plain ground."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from current_inputs import BOX, HERE, REGISTRY, digest, read, verify_inputs
from block_sources import BP, PLAINS, RF, Sources, islands, lake_controls, load_geography
from build_blends import field
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared


def review(root):
    data = Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp', BOX, root=data)
    verify_inputs()
    path = HERE/'current_r1/out/BLOCK_BINDINGS.json'
    identity = digest(path)
    assert identity == read(HERE/'current_r1/out/TERRAIN_SUMMARY.json')['block_table_sha256']
    table = read(path)
    sources = Sources(root, data)
    historical = read(sources.file(PLAINS, local=True, expected=table['source_sha256'][PLAINS]))
    evidence = {(r[0], r[1], r[2]): dict(zip(historical['columns'], r, strict=True)) for r in historical['blocks']}
    rules = {r['obligation_id']: r for r in read(REGISTRY)['obligations']}
    native = load_geography(sources)
    water, raised, lake_country = lake_controls(sources, rules)
    island, _ = islands(sources, native['dry'])
    ranges = field(sources, table, RF+'ranges_20260918_v3/lp_ranges.npz', 'range_id')
    rough = field(sources, table, RF+'uplift_field_20260927_v2_lp/lp_uplift_field.npz', 'region_id')
    atlas = LPGeologyMap.load()
    blocks = []
    for values in table['rows']:
        row = dict(zip(table['columns'], values, strict=True))
        if row['plain_proposal'] != 'steeper than the A1 bank (no category)':
            continue
        by, bx, instance = row['block_y'], row['block_x'], row['instance']
        source = evidence[instance, by, bx]
        assert source['corrected_proposal'] == row['plain_proposal']
        y, x = by*BP, bx*BP
        win = np.s_[y:y+BP, x:x+BP]
        dry = native['dry'][win] & (water[win] == 0)
        h, w = dry.shape
        layer = atlas.bind(np.arange(y,y+h)[:,None], np.arange(x,x+w)[None,:], land=dry,
                           rift_floor=native['rift'][win], fjord_district=native['fjord'][win])['bound_bits']
        assert int(dry.sum()) == row['dry_binding_cells']
        assert all(int(((layer == code) & dry).sum()) == count for code, count in row['bound_geology'])
        plain = dry & native['ledger_land'][win] & (native['classes'][win] == 12)
        contexts = dict(geology=layer != 0, island=island[win] > 0, range=ranges[win] > 0,
                        rough_region=rough[win] > 0, named_lake_country=lake_country[win], interior_raise=raised[win])
        unassigned = plain & ~np.logical_or.reduce(list(contexts.values()))
        blocks.append(dict(instance=instance, block_y=by, block_x=bx, original_eligible_plain_cells=int(plain.sum()),
                           remaining_plain_cells=int(unassigned.sum()),
                           historical_fall_m_per_km=source['fall_m_per_km'],
                           historical_elevation_m=source['elev_m'],
                           overlapping_specific_contexts={k:int((plain & a).sum()) for k,a in contexts.items()}))
    assert len(blocks) == 32
    for rel, sha in sources.ids.items():
        assert table['source_sha256'][rel] == sha, rel
    return dict(table_sha256=identity, historical_candidates=len(blocks),
                with_remaining_ground=sum(b['remaining_plain_cells'] > 0 for b in blocks),
                remaining_plain_cells=sum(b['remaining_plain_cells'] for b in blocks), blocks=blocks,
                interpretation='Only original class-12 plain ground outside the union of more specific controls is a candidate for a subtype decision. Historical heights and grades describe the old surface and do not govern production.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root','work','out'):
        parser.add_argument('--'+name, type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    (args.out/'STEEP_REVIEW.json').write_text(json.dumps(review(args.root),indent=2)+'\n', encoding='utf-8')
