"""Terminal native195 float32 delivery, original fixed restore and ownership merge."""
import json
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_fit_region_native_source_v2 import source_fields
import saral_driver_controls_v2 as SARAL

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    growth=load_json(bound(cfg['inputs']['growth']));native=load_json(bound(cfg['inputs']['native_inputs']))
    assert growth['passed'] and all(growth['checks'].values()) and growth['raw_growth_complete'] and growth['completed_steps']==growth['inherited_total_steps']==600
    assert growth['initial_region']==native['initial_region']==195 and native['native_working_inputs_verified'] and native['branch']=='native'
    assert growth['inputs']['native_inputs']==cfg['inputs']['native_inputs']
    prep=load_json(bound(native['inputs']['preparation']));box=prep['native_bbox']
    assert prep['passed'] and prep['full_driver_prepared'] and box==growth['native_bbox']==native['native_bbox']
    # Every immutable25-step parent is required; no missing prefix is concealed.
    node=growth;expected=600;chain=[]
    while True:
        assert node['passed'] and node['full_growth_step_verified'] and node['completed_steps']==expected and node['chunk_steps']==25
        assert node['algorithm_signature']==growth['algorithm_signature'] and node['journal_signature']==growth['journal_signature']
        commit=load_json(bound(node['commit']));blob=bound(node['checkpoint'])
        assert commit['state']['done']==expected and commit['signature']==growth['journal_signature'] and commit['blob']['sha256']==node['checkpoint']['sha256']
        chain.append(dict(step=expected,checkpoint=node['checkpoint'],commit=node['commit']))
        if expected==25:
            assert 'previous_growth' not in node['inputs'];break
        node=load_json(bound(node['inputs']['previous_growth']));expected-=25
    assert len(chain)==24
    with np.load(bound(native['payload']),allow_pickle=False) as f:
        start=f['z_start'];h,w=start.shape;own=np.unpackbits(f['packed_owned'],axis=1,count=w,bitorder='little').astype(bool)
        outlets=np.unpackbits(f['packed_outlets'],axis=1,count=w,bitorder='little').astype(bool)
    src=source_fields(dict(inputs=prep['inputs']),prep,('z_start','wet','island','saral_native_inner_bank','saral_native_land_target_m','carrand_minimum_land_height_m'))
    fixed=src['wet']|src['island']|src['saral_native_inner_bank'];target=src['z_start'].astype(np.float32);bank=src['saral_native_inner_bank']
    with np.load(bound(growth['checkpoint']),allow_pickle=False) as f:
        state=f['z64'];assert state.dtype==np.float64 and state.shape==start.shape and int(f['done'])==600 and int(f['stopped'])==-1
        assert len(f['hist'])==len(json.loads(str(f['records'])))==600
        assert str(f['sig'])==growth['journal_signature']
    raw=state.astype(np.float32)
    restored=SARAL.restore(raw,dict(fixed=fixed,wet=src['wet'],target=target))
    assembled=start.copy();assembled[own]=restored[own]
    y,x=np.nonzero(own);ids=(y+box[0])*8192+x+box[2]
    constrained=own&np.isfinite(src['carrand_minimum_land_height_m'])
    checks=dict(complete24_chunk_chain=len(chain)==24,registered_native_shape=list(start.shape)==native['native_shape']==[2569,1974],
        no_resampling=raw.shape==state.shape and growth['return_operator']['resampling'] is False and growth['return_operator']['filter'] is False,
        engine_float32_delivery_exact=np.array_equal(raw,state.astype(np.float32)),finite_arrays=all(bool(np.isfinite(a).all()) for a in (raw,restored,assembled)),
        native_float32=all(a.dtype==np.float32 for a in (raw,restored,assembled)),native_ownership_count=len(ids)==native['model_owned_cells']==1047515,
        fixed_not_owned=not bool((fixed&own).any()),fixed_start_exact=np.array_equal(start[fixed],target[fixed]),
        fixed_restore_exact=np.array_equal(restored[fixed],target[fixed]),assembled_fixed_exact=np.array_equal(assembled[fixed],target[fixed]),
        only_owned_merged=np.array_equal(assembled[~own],start[~own]) and np.array_equal(assembled[own],raw[own]),
        native_floor_support_empty=not bool(constrained.any()),inner_bank_heights_exact=np.array_equal(assembled[bank],src['saral_native_land_target_m'][bank].astype(np.float32)),
        dry_banks_nonoutlets=not bool(outlets[bank].any()))
    reserve=3*4*start.size+own.nbytes+ids.nbytes+4*1048576;assert reserve<220*1048576
    payload=report.parent/'CARRAND_NATIVE195_RAW_RETURN_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,engine_native_m=raw,tile_native_m=restored,assembled_native_m=assembled,packed_owned=np.packbits(own,axis=1,bitorder='little'),native_owned_index=ids,native_bbox=np.asarray(box))
    dest=report.parent/'CARRAND_NATIVE195_RAW_RETURN_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],preparation=native['inputs']['preparation'],source=prep['inputs']['regional_source'],payload=ref(payload),
        native_bbox=box,native_shape=list(start.shape),native_owned_cells=len(ids),retained_chunk_chain=chain,raw_native_return_complete=all(checks.values()),whole_fits_complete=False,terrain_complete=False,
        scope='Native195 after all600 steps: original engine float32 delivery with no interpolation/filter, fixed-control restoration and ownership-only assembly. Three native arrays retained separately. Raw pre-fit terrain only.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
