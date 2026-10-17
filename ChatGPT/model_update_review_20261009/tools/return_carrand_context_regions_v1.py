"""Return complete surrounding-context erosion through the registered local operator."""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_local_native_return_v1 import local_return
from carrand_fit_region_native_source_v2 import source_fields
import saral_driver_controls_v2 as SARAL
from world_model.checkpoint import CheckpointStore

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    batch=load_json(bound(cfg['inputs']['working_inputs']))
    expected={r['initial_region']:r for r in batch['regions']}
    assert batch['passed'] and len(expected)==51 and set(expected)=={r['initial_region'] for r in cfg['regions']}
    reserve=sum(37*int(np.prod(load_json(bound(r['control']))['native_shape']))+2*1048576 for r in batch['regions'])
    assert reserve<220*1048576, reserve
    rows=[];output_bytes=0
    for entry in cfg['regions']:
        receipt=load_json(bound(entry['receipt']));growth=load_json(bound(entry['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==entry['control']
        region=entry['initial_region'];total=growth['inherited_total_steps']
        assert growth['passed'] and all(growth['checks'].values()) and growth['raw_growth_complete'] and growth['completed_steps']==total and total in (300,600)
        assert growth['initial_region']==region and growth['inputs']['fine_grid']==expected[region]['control']
        fine=load_json(bound(growth['inputs']['fine_grid']));prep=load_json(bound(fine['inputs']['preparation']))
        assert prep['passed'] and prep['full_driver_prepared'] and fine['full_resampling_verified']
        box=prep['native_bbox'];assert box==growth['native_bbox']==fine['native_bbox']
        cp=bound(growth['final_commit']);store=CheckpointStore(cp.parent,growth['journal_signature'],max_blob_bytes=126*1048576,max_entries=256)
        commits=store.recover();assert len(commits)==len(growth['checkpoints']) and commits[-1]['state']['done']==total
        assert cp.name=='commit-%06d.json'%len(commits)
        assert file_identity(cp.parent/commits[-1]['blob']['path'])=={k:growth['final_checkpoint'][k] for k in ('bytes','sha256')}
        with np.load(bound(growth['final_checkpoint']),allow_pickle=False) as f:
            state=f['z64'];assert state.dtype==np.float64 and int(f['done'])==total and int(f['stopped'])==-1
            assert str(f['sig'])==growth['journal_signature'] and len(f['hist'])==len(json.loads(str(f['records'])))==total
        with np.load(bound(fine['start_payload']),allow_pickle=False) as f:
            model_start=f['z_start'];ry=f['repair_native_y'];rx=f['repair_native_x'];rz=f['repair_native_start_m']
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:start=f['zs']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];protected=f['driver_protect'];outlets=f['driver_outlets']
        src=source_fields(dict(inputs=prep['inputs']),prep,('z_start','wet','island','saral_native_inner_bank','saral_native_land_target_m','carrand_minimum_land_height_m'))
        inner=src['saral_native_inner_bank'];fixed=src['wet']|src['island']|inner;target=src['z_start'].astype(np.float32)
        assert not (own&fixed).any() and np.array_equal(start[fixed],target[fixed])
        filtered,operator=local_return(state,model_start,growth['inputs']['driver'],tuple(prep['native_shape']),ry,rx,rz)
        assert operator==growth['return_operator']
        restored=SARAL.restore(filtered,dict(fixed=fixed,wet=src['wet'],target=target))
        assembled=start.copy();assembled[own]=restored[own]
        constrained=own&np.isfinite(src['carrand_minimum_land_height_m']);floor=src['carrand_minimum_land_height_m'][constrained]
        margins=assembled[constrained].astype(np.float64)-floor
        yy,xx=np.nonzero(own);ids=(yy+box[0])*8192+xx+box[2]
        checks=dict(full_inherited_schedule=total==prep['inherited_tile_steps'],native_registration=filtered.shape==restored.shape==assembled.shape==own.shape==tuple(prep['native_shape']),
            native_float32=all(v.dtype==np.float32 for v in (filtered,restored,assembled)),finite_native=bool(np.isfinite(filtered).all() and np.isfinite(assembled).all()),
            owned_count=len(ids)==prep['owned_cells'],held_native_values_exact=np.array_equal(assembled[~own],start[~own]),
            only_owned_return_applied=np.array_equal(assembled[own],filtered[own]),fixed_restored=np.array_equal(restored[fixed],target[fixed]),
            fixed_controls_unchanged=np.array_equal(assembled[fixed],target[fixed]),all_native_floors=bool((margins>=0).all()),floor_count=int(constrained.sum())==fine['native_floor_cells'],
            inner_banks_protected=bool(protected[inner].all()) and not bool(outlets[inner].any()),
            inner_bank_heights=np.array_equal(assembled[inner],src['saral_native_land_target_m'][inner].astype(np.float32)))
        directory=report.parent/('region_%03d'%region);directory.mkdir(exist_ok=False)
        payload=directory/'CARRAND_CONTEXT_RAW_RETURN_v1.npz'
        with payload.open('xb') as f:np.savez_compressed(f,filtered_native_m=filtered,tile_native_m=restored,assembled_native_m=assembled,
            packed_owned=np.packbits(own,axis=1,bitorder='little'),native_owned_index=ids,native_bbox=np.asarray(box),
            native_floor_index=np.flatnonzero(constrained),native_floor_m=floor)
        output_bytes+=payload.stat().st_size;assert output_bytes<220*1048576
        dest=directory/'CARRAND_CONTEXT_RAW_RETURN_v1.json'
        write_new_json(dest,dict(passed=all(checks.values()),checks=checks,initial_region=region,inputs=dict(growth=entry['control'],growth_receipt=entry['receipt'],preparation=fine['inputs']['preparation'],source=prep['inputs']['regional_source'],fine_grid=growth['inputs']['fine_grid']),
            payload=ref(payload),native_bbox=box,native_owned_cells=len(ids),native_floor_cells=len(floor),repair_cells=len(ry),minimum_native_floor_margin_m=float(margins.min()) if len(margins) else None,
            return_operator=operator,raw_native_return_complete=all(checks.values()),whole_fits_complete=False))
        rows.append(dict(initial_region=region,control=ref(dest),payload=ref(payload),native_owned_cells=len(ids),passed=all(checks.values())))
        print('Context native return %03d passed=%s'%(region,all(checks.values())),flush=True)
        if not all(checks.values()):break
    checks=dict(all51_regions_returned=len(rows)==51,all_regional_checks=all(r['passed'] for r in rows),output_within_limit=output_bytes<220*1048576)
    dest=report.parent/'CARRAND_CONTEXT_NATIVE_RETURNS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,output_array_bytes=output_bytes,
        native_owned_cells=sum(r['native_owned_cells'] for r in rows),whole_fits_complete=False,terrain_complete=False,
        scope='Completed51 surrounding rows-up contexts, localized native return at seven registered cells, original fixed restoration and ownership-only assembly. Raw surfaces only; native195, main targets, whole fits and hydrology remain separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
