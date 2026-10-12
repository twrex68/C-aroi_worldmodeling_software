"""Complete northern growth-source controls and bounded serialization schedule."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_saral_terrain_reader_v13 import SaralSystemTerrain


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    group = read(cfg['inputs']['group']); a = arrays(group['payload']); b = group['native_bbox']
    mask = np.unpackbits(a['packed_target_growth_domain'], axis=1, bitorder='little')[:, :b[3]-b[2]].astype(bool)
    del a
    terrain = SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    indices = []; minima = []; queried = 0; wet_count = island_count = bank_count = valley_count = 0
    for y in range(0, len(mask), 32):
        yy, xx = np.nonzero(mask[y:y+32]); yy += y+b[0]; xx += b[2]
        for start in range(0, len(yy), 1024):
            sy, sx = yy[start:start+1024], xx[start:start+1024]; out = terrain.sample_native(sy, sx); queried += len(sy)
            wet_count += int((out['kind'] == 1).sum()); island_count += int((out['kind'] == 2).sum())
            bank_count += int((out['bank_contributors'] > 0).sum()); valley_count += int(out['valley_grade_applied'].sum())
            use = np.isfinite(out['minimum_land_m'])
            if use.any(): indices.append(sy[use].astype(np.int64)*8192+sx[use]); minima.append(out['minimum_land_m'][use])
    idx = np.concatenate(indices) if indices else np.empty(0, np.int64)
    floor = np.concatenate(minima) if minima else np.empty(0, np.float64)
    checks = dict(complete_current_group_sampled=queried == group['target_growth_cells'], all_current_fixed_water_excluded=wet_count == 0,
        no_island_source_override=island_count == 0, no_saral_bank_priority_overlap=bank_count == 0,
        no_saral_valley_priority_overlap=valley_count == 0, minimum_indices_unique=bool(np.all(np.diff(idx) > 0)))
    tiles = []; count = 0
    for y in range(b[0], b[1], 128):
        for x in range(b[2], b[3], 384):
            bb = [y, min(y+128, b[1]), x, min(x+384, b[3])]
            n = int(mask[bb[0]-b[0]:bb[1]-b[0], bb[2]-b[2]:bb[3]-b[2]].sum())
            if n:
                tiles.append(dict(id='tile_%03d'%len(tiles), bbox=bb, cells=n)); count += n
    # Start with five tiles per bounded job. The first part is the measured
    # serialization pilot; a compressed-size guard enforces the output cap.
    parts = [dict(part=i//5+1, tiles=tiles[i:i+5], cells=sum(t['cells'] for t in tiles[i:i+5])) for i in range(0, len(tiles), 5)]
    checks['scheduled_cells_exact'] = count == queried
    assert all(checks.values()), checks
    dest = report.parent/'CARRAND_NORTHERN_SOURCE_MINIMA_v1.npz'
    with dest.open('xb') as f: np.savez_compressed(f, native_index=idx, minimum_land_m=floor)
    out = report.parent/'CARRAND_NORTHERN_SOURCE_PLAN_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, native_bbox=b, cells=queried,
        finite_reader_floor_cells=len(idx), source_intersections=dict(water=wet_count, islands=island_count, banks=bank_count, valley=valley_count),
        tiles=tiles, parts=parts, payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest)),
        scope='Full current northern movable-source membership, current dry floors and a serial source export schedule. Physical fixed waters are saved separately. Full driver background/fitting support and terrain evolution remain.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
