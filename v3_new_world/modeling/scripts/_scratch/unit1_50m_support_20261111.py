"""Reuse source26 to prepare complete 50 m controls, never terrain.

The existing 25 m support receipt supplies footprint/anchor provenance only.
Native controls supply heights. Accepted pilot arrays are hash-checked only.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

import numpy as np
import cearoi_s12_sheet_geom_v3 as G
import l3_source_support_v26 as S

R = Path(__file__).resolve().parents[4]
B = R / 'ChatGPT/world_model/evidence/LP_R04_20261025'
read = lambda p: json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def save(p, doc):
    with p.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(doc, f, indent=2)
        f.write('\n')
        f.flush()
        os.fsync(f.fileno())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--plan', action='store_true')
    args = ap.parse_args()
    args.out.mkdir()
    started = time.perf_counter()
    prior_path = B / 'production_single_support_20261103/READBACK.json'
    prior = read(prior_path)
    native_path = B / 'tributary_inventory_20261031_v3/native_support.npz'
    receipt_path = native_path.with_name('TRIBUTARY.json')
    receipt = read(receipt_path)
    assert sha(native_path) == receipt['payload_sha256'] == prior['parent_native_payload_sha256']
    ledger = read(B / 'repair25_approved_cycle_20261101.json')
    accepted = ledger['profile_repair_review']
    pilot = R / accepted['surface']
    assert sha(pilot) == accepted['surface_sha256'] == prior['accepted_pilot_sha256']
    assert sha(Path(S.__file__)) == prior['source_producer_sha256']
    assert ledger['production_receiving_plan']['exact_pilot_embedding_required'] is False
    frame, geometry = S.plan_anchored_fine_frame(
        G.sheet_geom('lp'), prior['frame']['source_bounds_yxyx'], .050,
        13_000_000, prior['anchor_latlon'])
    cells = frame['H'] * frame['W']
    assert frame['source_bounds_yxyx'] == prior['frame']['source_bounds_yxyx']
    report = dict(status='COMPLETE_50M_CONTROL_GEOMETRY_ONLY', frame=frame,
                  geometry=geometry, cells=cells, saved_uncompressed_bytes=cells*12,
                  previous_cells=prior['frame']['H']*prior['frame']['W'],
                  fraction_of_previous_cells=cells/(prior['frame']['H']*prior['frame']['W']),
                  parent_native_payload_sha256=sha(native_path),
                  parent_native_receipt_sha256=sha(receipt_path),
                  previous_control_receipt_sha256=sha(prior_path),
                  accepted_pilot_sha256=sha(pilot), source_producer_sha256=sha(Path(S.__file__)),
                  geometry_producer_sha256=sha(Path(G.__file__)),
                  retained_physical_anchor_height_m=prior['retained_physical_anchor_height_m'],
                  native_basin_is_locator_not_frozen_boundary=True,
                  held_or_editable_mask_published=False, anchor_height_not_applied=True,
                  terrain_admitted=False, natural_banks_complete=False,
                  receiving_water='Palan Sea', receiving_shore_registration_verified=False,
                  layouts=0, terrain_attempts=0,
                  limitations=[
                      'Coarse interpolation carries controls only, not fine terrain or an accepted smooth seed.',
                      'Complete native basin coverage does not prove complete geomorphic banks or editable extent.',
                      'Each district requires 7-15 qualified varied Earth examples and final morphology/no-copy checks.',
                      'Source area, receiving continuation, course constraints and whole-unit fitting remain gated.',
                      'No old pilot values are pasted into the new grid.'])
    if not args.plan:
        with np.load(native_path, allow_pickle=False) as d:
            native = {k: d[k] for k in d.files}
        support, quality = S.prepare_fine_support(native, G.sheet_geom('lp'), frame, 12, 6, chunk_rows=48)
        assert support['valid'].all() and not support['source_protected'].any() and not support['water'].any()
        assert quality['complete_native_basin_cells'] == receipt['native_basin_cells'] == 1978
        saved = dict(baseline_m=support['baseline_m'], minimum_m=support['minimum_m'],
                     valid=support['valid'], native_basin_locator=support['basin_touch'],
                     authored_protected=support['source_protected'], water=support['water'])
        payload = args.out / 'read_support.npz'
        with payload.open('xb') as f:
            np.savez_compressed(f, **saved)
            f.flush()
            os.fsync(f.fileno())
        with np.load(payload, allow_pickle=False) as d:
            assert set(d.files) == set(saved)
            assert all(np.array_equal(d[k], v, equal_nan=True) for k, v in saved.items())
        ay, ax = frame['anchor_yx']
        anchor_height = float(saved['baseline_m'][ay, ax])
        assert anchor_height == prior['interpolated_baseline_anchor_height_m']
        assert sha(native_path) == report['parent_native_payload_sha256']
        assert sha(pilot) == report['accepted_pilot_sha256']
        report.update(status='COMPLETE_50M_CONTROL_SUPPORT_NOT_TERRAIN',
                      payload_sha256=sha(payload), payload_bytes=payload.stat().st_size,
                      saved_uncompressed_bytes=sum(a.nbytes for a in saved.values()),
                      quality=quality, interpolated_baseline_anchor_height_m=anchor_height)
        assert report['payload_bytes'] < 44_000_000
    report['worker_elapsed_seconds'] = time.perf_counter() - started
    save(args.out / 'READBACK.json', report)
    print(json.dumps({k: report[k] for k in ('status', 'cells', 'saved_uncompressed_bytes', 'worker_elapsed_seconds')}))


if __name__ == '__main__':
    main()
