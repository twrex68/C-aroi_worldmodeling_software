"""Independent saved-data checks for roster acceptance and retained support."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import rasterio
from pyproj import Transformer

ap = argparse.ArgumentParser()
for key in ('root', 'work', 'out'):
    ap.add_argument('--' + key, type=Path, required=True)
a = ap.parse_args()
a.work.mkdir()
a.out.mkdir()
D = Path(__file__).resolve().parent
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
q = read(D / 'retained_r1/out/RETAINED_QUALIFICATION.json')
assert q['complete'] and len(q['rows']) == 29
checks = []
for row in q['rows']:
    p = a.root / row['grid']
    assert sha(p) == row['grid_sha256']
    with rasterio.open(p) as ds:
        z = ds.read(1, masked=True)
        good = ~np.ma.getmaskarray(z) & np.isfinite(z.data)
        for sentinel in (-9999, -32768, -32767):
            good &= z.data != sentinel
        # Direct four-cell intersections, independent of reshape reduction.
        complete = good[::2, ::2] & good[1::2, ::2] & good[::2, 1::2] & good[1::2, 1::2]
        assert int(good.sum()) == row['numeric_cells']
        assert int(complete.sum()) == row['complete_registered_50m_cells']
        assert row['eligible_area_km2'] is None and not row['qualified']
        for c in row['candidates']:
            assert c['complete_registered_50m_cells_inside_study'] <= int(complete.sum())
            assert abs(c['projected_numeric_support_km2'] - c['complete_registered_50m_cells_inside_study'] / 400) < 1e-8
            assert not c['area_is_eligible']
        check = dict(id=row['id'], all_numeric_cells_checked=good.size,
                     all_complete_50m_cells_checked=complete.size, hashes_unchanged=True)
        if row['id'] == 'napf_upland':
            meta = read(a.root / row['readback'])
            tiles = {(int(s['stac_id'].split('_')[-1].split('-')[0]),
                      int(s['stac_id'].split('_')[-1].split('-')[1])) for s in meta['source_files']}
            tx = Transformer.from_crs(ds.crs, 2056, always_xy=True)
            residual = edge = 0
            # Independent row strips and direct tile lookup against a bounded
            # 2D table, rather than the producer's encoded membership array.
            table = np.zeros((100, 100), dtype=bool)
            x0, y0 = min(t[0] for t in tiles), min(t[1] for t in tiles)
            for x, y in tiles:
                table[y - y0, x - x0] = True
            cols = np.arange(ds.width)
            for rr in range(ds.height):
                x, y = tx.transform(ds.transform.c + (cols + .5) * 25,
                                    np.full(ds.width, ds.transform.f - (rr + .5) * 25))
                ix = np.floor(x / 1000).astype(int) - x0
                iy = np.floor(y / 1000).astype(int) - y0
                on = (ix >= 0) & (iy >= 0) & (ix < 100) & (iy < 100)
                requested = np.zeros(ds.width, dtype=bool)
                requested[on] = table[iy[on], ix[on]]
                missing = requested & ~good[rr]
                residual += int(missing.sum())
                distance = np.minimum.reduce([x % 1000, 1000 - x % 1000, y % 1000, 1000 - y % 1000])
                edge += int((missing & (distance < 25)).sum())
            assert residual == row['gap_diagnosis']['missing_centres_in_attempted_tiles']
            check.update(missing_in_requested_tiles=residual, missing_within_25m_of_tile_edges=edge,
                remaining_gap_cause='Edge sampling consistent' if residual == edge else 'Residual needs tile-level inspection')
        checks.append(check)
approval = read(D / 'APPROVAL.json')
bindings = []
for permit in approval['approved_rosters']:
    bank = permit['bank_id']
    p = a.root / f'ChatGPT/world_model/evidence/ncr13/plates_r1/out/{bank}/ROSTER.png'
    assert sha(p) == permit['image_sha256']
    cat = a.root / f'ChatGPT/world_model/evidence/ncr13/catalogue_r1/out/catalogue/{bank}/LONG_LIST.json'
    record = read(a.root / f'ChatGPT/world_model/evidence/ncr13/plates_r1/out/{bank}/RENDER.json')
    assert sha(cat) == record['catalogue_sha256']
    bindings.append(dict(bank=bank, image_sha256=sha(p), catalogue_sha256=sha(cat)))
assert len(bindings) == 11
state = read(D / 'retained_r1/out/BANK_QUALIFICATION_STATE.json')
assert len(state['banks']) == 11 and all(b['qualified_count'] == 0 for b in state['banks'])
tests = read(D / 'checks_r1/out/TESTS.json')
assert tests['passed'] and tests['tests_run'] == 395 and tests['skipped'] == []
for source in tests['test_sources']:
    assert sha(a.root / 'ChatGPT/world_model' / source['path']) == source['sha256']
(a.out / 'VERIFY.json').write_text(json.dumps(dict(passed=True, checks=checks, accepted_roster_bindings=bindings,
    tests=395, skips=0, qualified_new_banks=0, new_layouts=0, new_terrain_attempts=0,
    limits='All raster support cells checked. Study-window transformed-area counts retain the producer geometry screen and are not certified eligible areas.'), indent=2), encoding='utf-8')
