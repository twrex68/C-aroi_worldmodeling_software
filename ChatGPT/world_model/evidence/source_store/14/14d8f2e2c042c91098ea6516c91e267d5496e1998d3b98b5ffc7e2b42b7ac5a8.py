"""Adopt both immutable preparation halves after independent data checks."""
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound
from inspect_carrand_driver_preparation_v3 import assemble
from carrand_driver_water_priority_v1 import apply


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    first=load_json(bound(cfg['inputs']['primary']));second=load_json(bound(cfg['inputs']['secondary']))
    receipt=load_json(bound(cfg['inputs']['secondary_receipt']));assert second['passed'] and receipt['passed'] and receipt['accounting']['active_processes']==0
    checks=dict(primary_failed_only_wrong_stage_ceiling_gate=[k for k,v in first['checks'].items() if not v]==['ceilings_above_start'],
                six_primary_arrays_replayed_exact=all(second['checks']['primary_replay_exact_'+k] for k in ('zs','u','km','dmf','accf','ceil')),
                source_dependencies_closed=all(second['checks'].values()))
    arrays={}
    for doc in (first,second):
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            assert list(f['native_bbox'])==[104,1730,64,4828]
            for k,ref in doc['fields'].items():
                v=f[k];checks['bytes_'+k]=v.dtype.str==ref['dtype'] and list(v.shape)==ref['shape'] and hashlib.sha256(memoryview(v).cast('B')).hexdigest()==ref['sha256']
                arrays[k]=v
    src=assemble(load_json(bound(cfg['inputs']['source'])))
    priority=apply(src['cls'],src['protect'],src['outlets'],src['wet'],src['island'])
    own=arrays['owned'];fixed=src['fixed']|src['wet']|src['island'];finite=np.isfinite(src['carrand_minimum_land_height_m'])&own
    checks.update(ownership_exact=np.array_equal(own,src['saved_own']),
        physical_outlets_exact=np.array_equal(arrays['driver_outlets'],priority['outlets']),
        physical_protection_exact=np.array_equal(arrays['driver_protect'],priority['protect']|src['fixed']),
        fixed_heights_exact=np.array_equal(arrays['zs'][fixed],src['z_start'][fixed]),
        preparation_reference_exact=np.array_equal(arrays['zs_fit'],src['z_start'].astype(np.float32)),
        minimum_land_heights_preserved=bool((arrays['zs'][finite]>=src['carrand_minimum_land_height_m'][finite]).all()),
        water_never_owned=not bool((own&src['wet']).any()),islands_never_owned=not bool((own&src['island']).any()),
        selected_group_clear_of_original_tile_edge=not bool(own[0].any() or own[-1].any() or own[:,0].any() or own[:,-1].any()))
    share=float((own&arrays['upl_tr']).sum()/own.sum());steps=300 if share>=.9 else 600;scale=600/steps
    checks={k:bool(v) for k,v in checks.items()};dest=report.parent/'CARRAND_NATIVE_PREPARATION_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],payloads=dict(primary=first['payload'],secondary=second['payload']),
        native_bbox=[104,1730,64,4828],native_shape=[1626,4764],source_cells=own.size,owned_cells=int(own.sum()),movable_floor_cells=int(finite.sum()),
        fixed_water_cells=int(src['wet'].sum()),fixed_island_cells=int(src['island'].sum()),upland_share=share,inherited_tile_steps=steps,inherited_upland_scale=scale,
        full_driver_prepared=all(checks.values()),terrain_grown=False,whole_fits_complete=False,
        scope='Original pre-growth native driver fields accepted, not final fitted terrain. Global operands and complete finite support were supplied; primary arrays match a second fresh execution bit-for-bit. Post-growth ceiling fitting remains mandatory. Fine resampling, floor-aware erosion, full-state recovery and hydrology remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
