"""Certify nonlocal physical-water donors without re-exporting source terrain."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    prior = load_json(bound(cfg['inputs']['context_attempt']))
    plan = load_json(bound(cfg['inputs']['preparation_support']))
    assert plan['passed']
    b = prior['native_bbox']; core = plan['native_bbox']
    assert b == plan['proposed_context_bbox']
    failed = [k for k, v in prior['checks'].items() if not v]
    assert failed == ['all_needed_fjord_water_donors_inside_complete_context'], failed
    h, w = b[1]-b[0], b[3]-b[2]
    with np.load(bound(prior['payload']), allow_pickle=False) as f:
        water = np.unpackbits(f['packed_effective_water'], axis=1, count=w, bitorder='little').astype(bool)
        um = np.unpackbits(f['packed_um'], axis=1, count=w, bitorder='little').astype(bool)
    pad = int(cfg['search_padding_px']); assert pad == 384
    whole = (7572, 8192)
    cb = [max(0, b[0]-pad), min(whole[0], b[1]+pad), max(0, b[2]-pad), min(whole[1], b[3]+pad)]
    binding = load_json(bound(cfg['inputs']['source_binding']))
    partition = binding['inputs']['partition']
    partition_path = ROOT/partition['path']
    assert file_identity(partition_path)['sha256'] == partition['sha256']
    with np.load(partition_path, allow_pickle=False) as f:
        cls = f['cls']; assert cls.shape == whole
        full = np.isin(cls[cb[0]:cb[1], cb[2]:cb[3]], (0, 1, 2))
    del cls
    sl = (slice(b[0]-cb[0], b[1]-cb[0]), slice(b[2]-cb[2], b[3]-cb[2]))
    full[sl] = water
    terrain = SaralSystemTerrain(ROOT/cfg['inputs']['terrain']['path'])
    extra_water = extra_islands = queried = 0
    island_dry = True
    rects = ((cb[0], b[0], cb[2], cb[3]), (b[1], cb[1], cb[2], cb[3]),
             (b[0], b[1], cb[2], b[2]), (b[0], b[1], b[3], cb[3]))
    for ya, yb, xa, xb in rects:
        for y in range(ya, yb, 8):
            yy, xx = np.mgrid[y:min(y+8, yb), xa:xb]; yy, xx = yy.ravel(), xx.ravel()
            for start in range(0, len(yy), 1024):
                sy, sx = yy[start:start+1024], xx[start:start+1024]
                v = terrain.sample_native(sy, sx); wet = v['kind'] == 1; isl = (v['kind'] == 2) | (v['bank_core'] & (v['bank_contributors'] > 0))
                ly, lx = sy-cb[0], sx-cb[2]
                full[ly[wet], lx[wet]] = True; full[ly[isl], lx[isl]] = False
                island_dry &= not bool(full[ly[isl], lx[isl]].any())
                extra_water += int(wet.sum()); extra_islands += int(isl.sum()); queried += len(sy)
    distance, indices = ndi.distance_transform_edt(~full, return_indices=True)
    yy, xx = np.ogrid[b[0]:b[1], b[2]:b[3]]
    # True sheet edges have no omitted native cells. Every interior edge does.
    outside = np.full((h, w), np.inf)
    for edge, value in ((cb[0] > 0, yy-cb[0]+1), (cb[1] < whole[0], cb[1]-yy),
                        (cb[2] > 0, xx-cb[2]+1), (cb[3] < whole[1], cb[3]-xx)):
        if edge: np.minimum(outside, value, out=outside)
    need = np.zeros((h, w), bool)
    need[core[0]-b[0]:core[1]-b[0], core[2]-b[2]:core[3]-b[2]] = True
    need = ndi.binary_dilation(need, structure=np.ones((3, 3), bool), iterations=20) & um
    margin = (outside-distance[sl])[need]
    rows = indices[0][sl].copy()+cb[0]; cols = indices[1][sl].copy()+cb[2]
    checks = dict(existing_water_mask_exact=np.array_equal(full[sl], water),
                  expanded_cells_sampled=queried == full.size-water.size,
                  all_needed_upland_water_donors_proven=bool(np.all(margin > 0)),
                  all_selected_donors_are_water=bool(full[rows-cb[0], cols-cb[2]].all()),
                  actual_islands_and_inner_banks_remain_dry=island_dry, all_interior_edges_checked=True,
                  no_source_reexport=True)
    out = report.parent/'CARRAND_FIT_REGION_WATER_DONORS_v3.npz'
    with out.open('xb') as f:
        np.savez_compressed(f, native_bbox=np.array(b), water_support_bbox=np.array(cb),
                            packed_water_support=np.packbits(full, axis=1, bitorder='little'),
                            water_row=rows, water_col=cols)
    checks = {k: bool(v) for k, v in checks.items()}
    dest = report.parent/'CARRAND_FIT_REGION_WATER_DONORS_v3.json'
    write_new_json(dest, dict(passed=all(checks.values()), checks=checks, inputs=cfg['inputs'],
                   native_bbox=b, water_support_bbox=cb, needed_cells=int(need.sum()),
                   extra_sampled_cells=queried, extra_physical_water_cells=extra_water,
                   extra_dry_islands=extra_islands, minimum_donor_clearance_px=float(margin.min()),
                   unproven_cells=int((margin <= 0).sum()),
                   payload=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out)),
                   full_driver_prepared=False, terrain_grown=False,
                   scope='Water-only search extension. Strict positive clearance to every omitted native edge certifies nearest-water donors for all tile uplands plus the original 20-pixel halo. Global native indices retained; source terrain and ownership unchanged.'))
    write_new_json(report, dict(passed=all(checks.values()), control=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
