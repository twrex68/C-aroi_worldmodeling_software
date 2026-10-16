"""Return completed float64 erosion journals through the original native operator.

Preserve the native filter output, fixed-control restoration and ownership-only
assembly separately. These are raw pre-fit surfaces, not final terrain.
"""
import hashlib
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_native_return_v1 import original_return
from carrand_fit_region_native_source_v2 import source_fields
import saral_driver_controls_v2 as SARAL
from world_model.checkpoint import CheckpointStore


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    membership=load_json(bound(cfg['inputs']['prepared_membership']))
    assert membership['passed'] and membership['full_prepared_fit_membership_complete']
    with np.load(bound(membership['native_membership']),allow_pickle=False) as f:
        fit_idx=f['native_index'];fit_region=f['initial_growth_region']
    rows=[];output_bytes=0
    for entry in cfg['regions']:
        receipt=load_json(bound(entry['receipt']));growth=load_json(bound(entry['control']))
        assert receipt['passed'] and receipt['accounting']['active_processes']==0 and not receipt['changed']
        assert receipt['result']['control']==entry['control']
        assert growth['passed'] and all(growth['checks'].values()) and growth['raw_growth_complete']
        assert growth['completed_steps']==growth['inherited_total_steps']==600
        region=growth['initial_region'];assert region==entry['initial_region']
        prep=load_json(bound(growth['inputs']['preparation']));fine=load_json(bound(growth['inputs']['fine_grid']))
        assert prep['passed'] and prep['full_driver_prepared'] and fine['passed'] and fine['full_resampling_verified']
        box=prep['native_bbox'];assert box==growth['native_bbox']==fine['native_bbox']
        cp=bound(growth['final_commit']);journal=CheckpointStore(cp.parent,growth['journal_signature'],max_blob_bytes=126*1048576,max_entries=256)
        commits=journal.recover();assert len(commits)==len(growth['checkpoints'])==12
        assert commits[-1]['state']['done']==600 and commits[-1]['signature']==growth['journal_signature']
        assert file_identity(cp.parent/commits[-1]['blob']['path'])=={k:growth['final_checkpoint'][k] for k in ('bytes','sha256')}
        with np.load(bound(growth['final_checkpoint']),allow_pickle=False) as f:
            state=f['z64'];done=int(f['done']);stopped=int(f['stopped']);signature=str(f['sig'])
            records=json.loads(str(f['records']));history=f['hist']
        assert state.dtype==np.float64 and done==600 and stopped==-1 and len(history)==len(records)==600
        assert signature==growth['journal_signature']
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:start=f['zs']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];protect=f['driver_protect'];outlets=f['driver_outlets']
        source_cfg=dict(inputs=growth['inputs'])
        src=source_fields(source_cfg,prep,('z_start','wet','island','saral_native_inner_bank','saral_native_land_target_m','carrand_minimum_land_height_m','upl_group','upl_type'))
        fixed=src['wet']|src['island']|src['saral_native_inner_bank']
        target=src['z_start'].astype(np.float32)
        assert not (own&fixed).any() and np.array_equal(start[fixed],target[fixed])
        filtered,operator=original_return(state,growth['inputs']['driver'],tuple(prep['native_shape']))
        assert operator==growth['return_operator']
        restored=SARAL.restore(filtered,dict(fixed=fixed,wet=src['wet'],target=target))
        assembled=start.copy();assembled[own]=restored[own]
        constrained=own&np.isfinite(src['carrand_minimum_land_height_m'])
        margins=assembled[constrained].astype(np.float64)-src['carrand_minimum_land_height_m'][constrained]
        yy,xx=np.where(own);ids=(yy+box[0])*8192+xx+box[2]
        # Compare selected native fit members to the independent complete proof.
        expected=fit_idx[fit_region==region]
        selected=ids[np.isin(ids,expected)]
        inner=src['saral_native_inner_bank']
        checks=dict(complete_immutable_original_schedule=done==600 and stopped==-1,
            native_shapes_exact=filtered.shape==restored.shape==assembled.shape==own.shape==tuple(prep['native_shape']),
            original_native_dtype=filtered.dtype==restored.dtype==assembled.dtype==np.float32,
            all_native_values_finite=bool(np.isfinite(assembled).all() and np.isfinite(filtered).all()),
            source_ownership_count_exact=int(own.sum())==prep['owned_cells'],
            fixed_controls_restored_exact=np.array_equal(restored[fixed],target[fixed]),
            only_owned_cells_assembled=np.array_equal(assembled[~own],start[~own]),
            owned_values_equal_original_return=np.array_equal(assembled[own],filtered[own]),
            fixed_water_islands_banks_unchanged=np.array_equal(assembled[fixed],target[fixed]),
            all_native_shore_floors_preserved=bool((margins>=0).all()),
            dry_inner_banks_remain_protected_nonoutlets=bool(protect[inner].all()) and not bool(outlets[inner].any()),
            approved_inner_bank_heights_exact=np.array_equal(assembled[inner],src['saral_native_land_target_m'][inner].astype(np.float32)),
            independently_verified_fit_members_present=np.array_equal(selected,expected))
        directory=report.parent/('region_%03d'%region);directory.mkdir(exist_ok=False)
        payload=directory/'CARRAND_NATIVE_RAW_RETURN_v2.npz'
        with payload.open('xb') as f:
            np.savez_compressed(f,filtered_native_m=filtered,tile_native_m=restored,assembled_native_m=assembled,
                packed_owned=np.packbits(own,axis=1,bitorder='little'),native_owned_index=ids,native_bbox=np.asarray(box),
                native_floor_index=np.flatnonzero(constrained),native_floor_m=src['carrand_minimum_land_height_m'][constrained])
        output_bytes+=payload.stat().st_size;assert output_bytes<220*1048576
        path=directory/'CARRAND_NATIVE_RAW_RETURN_v2.json'
        record=dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},initial_region=region,
            inputs=dict(growth=entry['control'],growth_receipt=entry['receipt'],preparation=growth['inputs']['preparation'],
                source=growth['inputs']['regional_source'],final_checkpoint=growth['final_checkpoint'],final_commit=growth['final_commit'],driver=growth['inputs']['driver']),
            payload=ref(payload),native_bbox=box,native_shape=list(own.shape),native_owned_cells=len(ids),native_fit_cells=len(expected),
            native_floor_cells=int(constrained.sum()),minimum_native_floor_margin_m=float(margins.min()) if margins.size else None,
            fixed_water_cells=int(src['wet'].sum()),fixed_island_cells=int(src['island'].sum()),fixed_inner_bank_cells=int(inner.sum()),
            filtered_fixed_cells_changed=int(np.count_nonzero(filtered[fixed]!=target[fixed])),original_return_operator=operator,
            raw_native_return_complete=all(checks.values()),whole_fits_complete=False,
            scope='Complete original rows-up native return after600 erosion steps, followed by original fixed-control restore and ownership-only assembly. All three native arrays are retained. This regional raw surface is not fitted or final terrain; surrounding buffer ownership remains elsewhere.')
        write_new_json(path,record);rows.append(dict(initial_region=region,passed=record['passed'],control=ref(path),payload=ref(payload),
            native_owned_cells=len(ids),native_fit_cells=len(expected),native_floor_cells=int(constrained.sum())))
        print('Native return region %03d: %d owned cells, passed=%s'%(region,len(ids),record['passed']),flush=True)
        if not record['passed']:break
    checks=dict(all_requested_complete_regions_returned=len(rows)==len(cfg['regions']),all_regional_checks_pass=all(r['passed'] for r in rows),
        no_partial_growth_consumed=True,all_outputs_within_budget=output_bytes<220*1048576)
    path=report.parent/'CARRAND_COMPLETED_NATIVE_RETURNS_v2.json'
    write_new_json(path,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,output_array_bytes=output_bytes,
        native_owned_cells=sum(r['native_owned_cells'] for r in rows),native_fit_cells=sum(r['native_fit_cells'] for r in rows),
        whole_fits_complete=False,whole_native_assembly_complete=False,terrain_complete=False,
        scope='Batch of completed-region raw native returns. Whole connected native assembly and group fitting still require all other regions and complete fitting operands. No erosion rerun.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(path)))
