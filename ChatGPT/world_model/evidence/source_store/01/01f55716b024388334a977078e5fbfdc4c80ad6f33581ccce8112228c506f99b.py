"""Preserve assembled current-datum source fields for complete growth membership."""
import gc
import io
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from adopt_saral_feature_cuts_v2 import read, arrays
from carrand_final_source_reader_v1 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum, registered
from carrand_source_support_v2 import rebase_stage_c
from inspect_carrand_source_support_v1 import member_crops


RELATIVE = ('u_shape','k_mult','d_mult','acc_crit_km2','family','upl_type','upl_group','canyon_h','protect','outlets','lem_extra','pass_col')


def digest(fields, names):
    h = hashlib.sha256()
    for k in names:
        a = np.ascontiguousarray(fields[k]); h.update(k.encode()); h.update(a.dtype.str.encode()); h.update(a.tobytes())
    return h.hexdigest()


def worker(report, profile):
    cfg = load_json(profile)
    for k, ref in cfg['inputs'].items():
        assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256'], k
    plan = read(cfg['inputs']['plan']); part = next(r for r in plan['parts'] if r['part'] == cfg['part'])
    group = read(plan['inputs']['group']); a = arrays(group['payload']); b = group['native_bbox']
    mask = np.unpackbits(a['packed_target_growth_domain'], axis=1, bitorder='little')[:, :b[3]-b[2]].astype(bool); del a
    floors = arrays(plan['payload']); source_binding = read(cfg['inputs']['source_binding'])
    source_reader = FinalSourceReader(source_binding, cfg['dy_km'], cfg['dx_km']); datum = RegionalDatum(read(cfg['inputs']['datum_binding']))
    with np.load(ROOT/cfg['inputs']['scaffold']['path'], allow_pickle=False) as f:
        shore = f['native_shore_index']; floor = f['native_shore_minimum_m']
    shore_y = shore//datum.shape[1]+datum.origin[0]; shore_x = shore%datum.shape[1]+datum.origin[1]
    levels = arrays(read(cfg['inputs']['northern_levels'])['payload'])
    land_masks = member_crops(ROOT/source_binding['inputs']['partition']['path'], 'land_final', [t['bbox'] for t in part['tiles']])
    rows = []; total_bytes = 0; checks = {}
    for tile, land in zip(part['tiles'], land_masks):
        box = tile['bbox']; fields, stats = source_reader.rectangle(box)
        own = mask[box[0]-b[0]:box[1]-b[0], box[2]-b[2]:box[3]-b[2]]
        yy, xx = np.mgrid[box[0]:box[1], box[2]:box[3]]; index = (yy*8192+xx)[own]
        assert len(index) == tile['cells']
        support = datum.rectangle(box)
        dry = land & ~np.isin(fields['cls'], (0,1,2,3)) & (fields['lake_id'] == 0)
        minimum = np.full(own.shape, -np.inf, np.float32)
        use = (shore_y >= box[0]) & (shore_y < box[1]) & (shore_x >= box[2]) & (shore_x < box[3])
        minimum[shore_y[use]-box[0], shore_x[use]-box[2]] = floor[use]
        northern = registered(levels['dry_bank_minimum_m'], levels['native_origin_yx'], box, np.nan)
        use = np.isfinite(northern) & dry; minimum[use] = np.maximum(minimum[use], northern[use])
        fy, fx = floors['native_index']//8192, floors['native_index']%8192
        use = (fy >= box[0]) & (fy < box[1]) & (fx >= box[2]) & (fx < box[3])
        sy, sx = fy[use]-box[0], fx[use]-box[2]
        minimum[sy,sx] = np.maximum(minimum[sy,sx], floors['minimum_land_m'][use])
        allowed = own & dry & (support['blend_weight'] > 0)
        # Any floor beyond the registered raise requires a separate priority
        # decision/consumer; never silently drop it or widen the raise here.
        assert not np.any(own & np.isfinite(minimum) & ~allowed), 'Dry floor outside registered raise support'
        support.update(eligible_land=allowed, selected_water=np.zeros(own.shape, bool), water_surface_m=np.zeros(own.shape),
            minimum_land_height_m=minimum, binding=cfg['inputs']['datum_binding'])
        current, summary = rebase_stage_c(fields, fields['reference'], fields['cls'], support)
        rowchecks = dict(relative_fields_exact=all(np.array_equal(fields[k][own], current[k][own]) for k in RELATIVE),
            all_source_heights_finite=bool(np.isfinite(current['z_start'][own]).all()),
            all_reference_heights_finite=bool(np.isfinite(current['carrand_reference_m'][own]).all()),
            all_own_shore_floors_met=bool(np.all(current['z_start'][own] >= minimum[own]-.002)),
            support_excludes_current_water=not current['carrand_selected_water'].any(),
            outside_raise_unchanged=all(np.array_equal(fields[k][own & ~allowed], current[k][own & ~allowed], equal_nan=True) for k in fields),
            initial_source_membership_preserved=bool(np.all(current['u_shape'][own] > 0)))
        for k, v in rowchecks.items(): checks[tile['id']+'_'+k] = bool(v)
        assert all(rowchecks.values()), rowchecks
        saved = {k: v[own].copy() for k, v in current.items()}; saved.update(native_index=index,
            carrand_minimum_land_height_m=minimum[own], legacy_lake_id=fields['lake_id'][own], legacy_reference_m=fields['reference'][own])
        buf = io.BytesIO(); np.savez_compressed(buf, **saved); encoded = buf.getvalue(); total_bytes += len(encoded)
        assert total_bytes < 7*1024*1024, 'Part output guard'
        dest = report.parent/(tile['id']+'_current_source_v1.npz')
        with dest.open('xb') as f: f.write(encoded)
        rows.append(dict(**tile, source_context=stats, carry_summary=summary, relative_field_names=list(RELATIVE),
            original_relative_sha256=digest({k: fields[k][own] for k in RELATIVE}, RELATIVE),
            owned_plain_cells=int(current['carrand_plain_active'][own].sum()),
            owned_carried_feature_cells=int((current['carrand_feature_shift_m'][own] > 0).sum()),
            owned_floor_cells=int(np.isfinite(minimum[own]).sum()),
            payload=dict(path=dest.relative_to(ROOT).as_posix(), **file_identity(dest))))
        del fields, current, saved, support, encoded, buf; gc.collect()
    out = report.parent/'CARRAND_NORTHERN_SOURCE_PART_v1.json'
    write_new_json(out, dict(passed=True, inputs=cfg['inputs'], checks=checks, part=cfg['part'], cells=sum(r['cells'] for r in rows),
        tiles=rows, array_bytes=total_bytes, scope='Current datum source fields at all movable northern source cells in this scheduled part. Native ownership and relative processes preserved. Full group background/fitting support and D47 evolution remain.'))
    write_new_json(report, dict(passed=True, control=dict(path=out.relative_to(ROOT).as_posix(), **file_identity(out))))
