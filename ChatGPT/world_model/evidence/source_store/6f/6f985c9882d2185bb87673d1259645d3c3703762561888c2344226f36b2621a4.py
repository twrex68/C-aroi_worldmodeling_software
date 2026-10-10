"""Independent saved-window, source-contract and checkpoint replay checks."""
from pathlib import Path
import ast
import io
import numpy as np
import carrand_source_support_v2 as carry
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
from world_model.checkpoint import CheckpointStore
PROFILE=PKG/'profiles/carrand_source_carry_v3.json'


def worker(report):
    cfg=load_json(PROFILE);folder=PKG/'evidence/carrand_source_carry_v3.work'
    receipt=load_json(PKG/'evidence/carrand_source_carry_v3.json')
    record=load_json(folder/'CARRAND_SOURCE_CARRY_v3.json');checks={}
    checks['bounded_proof_complete']=receipt['passed'] and receipt['accounting']['active_processes']==0
    checks['control_and_plate_hashes']=all(file_identity(ROOT/receipt['result'][k]['path'])=={j:receipt['result'][k][j] for j in ('sha256','bytes')} for k in ('control','plate'))
    checks['pinned_inputs_unchanged']=record['inputs']==cfg['inputs'] and all(file_identity(ROOT/v['path'])['sha256']==v['sha256'] for v in cfg['inputs'].values())
    checks['originals_and_candidates_bound']=all(file_identity(ROOT/r[k]['path'])['sha256']==r[k]['sha256'] for r in record['candidates']['producers'] for k in ('original','candidate'))
    journal=CheckpointStore(folder/'checkpoints',record['checkpoint_signature'],max_blob_bytes=1024*1024,max_entries=8)
    entries=journal.recover();checks['complete_five_window_checkpoint_chain']=len(entries)==len(record['windows'])==5
    replay=True;scope=True;refs=True;headroom=True;water=True;shore=True;blend=True;null=True;registration=True;pre=True;stats=True
    seam_path=next(ROOT/r['candidate']['path'] for r in record['candidates']['producers'] if 'seam_grade' in r['original']['path'])
    seam_tree=ast.parse(seam_path.read_text(encoding='utf-8'))
    seam_nodes=[n for n in ast.walk(seam_tree) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='reference_from_field']
    checks['seam_reference_hook_present']=len(seam_nodes)==1
    edge_metrics=[]
    oldfolder=PKG/'evidence/carrand_source_carry_v1.work'
    oldrecord=load_json(oldfolder/'CARRAND_SOURCE_CARRY_v1.json')
    oldjournal=CheckpointStore(oldfolder/'checkpoints',oldrecord['checkpoint_signature'],max_blob_bytes=1024*1024,max_entries=8)
    oldentries=oldjournal.recover()
    raised_all=np.load(ROOT/cfg['inputs']['raise_mask']['path'],allow_pickle=False)
    for index,(win,entry) in enumerate(zip(record['windows'],entries)):
        registration &= entry['state']['window']==win['id'] and entry['state']['native_bbox']==win['bbox'] and entry['state']['next_window']==index+1
        with np.load(ROOT/win['source_payload']['path'],allow_pickle=False) as a:original={k:a[k] for k in a.files}
        fields={k:v for k,v in original.items() if k not in ('cls','land','water_feature_id','z_reference','native_bbox')}
        ya,yb,xa,xb=win['bbox'];manifest=ROOT/win['support_manifest']['path']
        registration &= file_identity(manifest)=={k:win['support_manifest'][k] for k in ('sha256','bytes')}
        pack=carry.load_pack(manifest,original['cls'].shape,(ya,xa))
        raw=(folder/'checkpoints'/entry['blob']['path']).read_bytes()
        with np.load(io.BytesIO(raw),allow_pickle=False) as a:saved={k:a[k] for k in a.files}
        # Fresh process replay uses the saved inputs and reopens committed output.
        recomputed,summary=carry.rebase_stage_c(fields,original['z_reference'],original['cls'],pack)
        replay &= saved.keys()==recomputed.keys() and all(np.array_equal(saved[k],recomputed[k],equal_nan=True) for k in saved)
        unchanged,empty=carry.rebase_stage_c(fields,original['z_reference'],original['cls'])
        null &= unchanged is fields and empty=={}
        m=pack['eligible_land'];wet=pack['selected_water'];active=m|wet
        feature=(fields['upl_type']>0)|fields['lem_extra']|np.isin(original['cls'],(4,5,6));plain=m&(original['cls']==12)&~feature
        scope &= np.array_equal(plain,saved['carrand_plain_active']) and not np.any(m&wet) and not np.any(m&np.isin(original['cls'],(0,1,2,3)))
        scope &= all(np.array_equal(fields[k][~active],saved[k][~active],equal_nan=True) for k in fields)
        for key in ('u_shape','k_mult','d_mult','acc_crit_km2','upl_type','upl_group','canyon_h','protect','outlets','lem_extra'):
            scope &= np.array_equal(fields[key],saved[key])
        expected=original['z_reference'].astype(float)+pack['blend_weight']*(pack['target_base_m']-original['z_reference'].astype(float))
        expected[plain]=np.maximum(expected[plain],pack['minimum_land_height_m'][plain])
        refs &= np.max(np.abs(saved['z_start'][plain].astype(float)-expected[plain]))<.0002
        refs &= np.array_equal(saved['z_start'][plain],saved['carrand_reference_m'][plain])
        env=dict(CARRAND=carry,F=saved,sw=(slice(None),slice(None)),z_rec=original['z_reference'])
        exec(compile(ast.Module(body=seam_nodes,type_ignores=[]),str(seam_path),'exec'),env)
        refs &= np.array_equal(env['z_rec'],saved['carrand_reference_m'])
        delta=saved['carrand_feature_shift_m'];carried=m&~plain
        for key,domain in (('ceiling',np.isfinite(fields['ceiling'])),('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)):
            selected=carried&domain
            if selected.any():headroom &= np.max(np.abs((saved[key][selected].astype(float)-saved['z_start'][selected])-(fields[key][selected].astype(float)-fields['z_start'][selected])))<.002
        water &= np.array_equal(saved['z_start'][wet],pack['water_surface_m'][wet]) and np.array_equal(saved['carrand_reference_m'][wet],pack['water_surface_m'][wet])
        near=np.isfinite(pack['minimum_land_height_m'])
        shore &= np.all(saved['z_start'][near]>=pack['minimum_land_height_m'][near]-.002) and np.all(saved['carrand_reference_m'][near]>=pack['minimum_land_height_m'][near]-.002)
        # Independent analytic carry across a sweep of pre-raise fractions.
        for fraction in (0.,.25,.5,.95,1.):
            sel=carried&(fields['upl_type']>0)
            a=fields['z_start'][sel].astype(float);b=fields['upl_peak'][sel].astype(float);d=delta[sel].astype(float)
            old=a+np.maximum(b-a,0)*fraction
            new=saved['z_start'][sel].astype(float)+np.maximum(saved['upl_peak'][sel].astype(float)-saved['z_start'][sel],0)*fraction
            pre &= np.max(np.abs(new-old-d),initial=0)<.002
        stats &= summary==win['summary']
        # Compare the actual boundary increment to v1 on the identical Osul window.
        if win['id']=='osul_shore':
            core=raised_all[ya-1150:yb-1150,xa-2088:xb-2088]
            with np.load(io.BytesIO((oldfolder/'checkpoints'/oldentries[index]['blob']['path']).read_bytes()),allow_pickle=False) as a:oldstart=a['z_start']
            increments=[oldstart.astype(float)-fields['z_start'],saved['z_start'].astype(float)-fields['z_start']]
            jumps=[]
            dry=(original['land']==1)&~np.isin(original['cls'],(0,1,2,3))&(original['water_feature_id']==0)
            for increment in increments:
                edges=[]
                for axis in (0,1):
                    if axis==0:edge=(core[1:]!=core[:-1])&dry[1:]&dry[:-1]
                    else:edge=(core[:,1:]!=core[:,:-1])&dry[:,1:]&dry[:,:-1]
                    edges.extend(np.abs(np.diff(increment,axis=axis))[edge].tolist())
                jumps.append(max(edges))
            edge_metrics.append(dict(window=win['id'],v1_max_raise_edge_step_m=jumps[0],v3_max_raise_edge_step_m=jumps[1]))
            blend &= jumps[1]<.15*jumps[0]
    checks.update(native_pack_registration=bool(registration),fresh_process_checkpoint_replay_exact=bool(replay),
        null_interface_unchanged=bool(null),native_scope_and_relative_process_fields_preserved=bool(scope),
        plain_and_seam_reference_carry=bool(refs),feature_headroom_preserved=bool(headroom),
        selected_water_levels_preserved=bool(water),dry_shores_above_own_selected_lake=bool(shore),
        pre_raise_fraction_sweep_keeps_datum=bool(pre),reported_window_metrics_correct=bool(stats),
        raise_boundary_step_reduced_by_over_85_percent=bool(blend))
    checks['own_genuine_plain_mean_calibration']=all(abs(v['calibrated_genuine_plain_mean_m']-v['required_plain_mean_m'])<.01 and v['plain_cells']>0 for v in record['calibrations'])
    # Exercise a meaningful physical edge case: cap base and summit together.
    fields={k:np.zeros((1,1),np.float32) for k in ('z_start','ceiling','upl_mean','upl_peak','lone_target','canyon_base','canyon_h')}
    fields.update(z_start=np.array([[8000]],np.float32),ceiling=np.array([[8420]],np.float32),upl_mean=np.array([[8300]],np.float32),upl_peak=np.array([[8400]],np.float32),upl_type=np.ones((1,1),np.uint8),lem_extra=np.zeros((1,1),bool),protect=np.zeros((1,1),bool))
    pack=dict(target_base_m=np.array([[9000]],np.float32),baseline_base_m=np.array([[8000]],np.float32),eligible_land=np.ones((1,1),bool),selected_water=np.zeros((1,1),bool),water_surface_m=np.zeros((1,1),np.float32),binding={'fixture':'planetary-cap'})
    result,_=carry.rebase_stage_c(fields,np.array([[8000]],np.float32),np.array([[4]],np.uint8),pack)
    checks['planetary_cap_preserves_feature_relief']=result['ceiling'][0,0]==8424 and result['z_start'][0,0]==8004 and result['upl_peak'][0,0]==8404
    pack['minimum_land_height_m']=np.array([[8500]],np.float32)
    try:carry.rebase_stage_c(fields,np.array([[8000]],np.float32),np.array([[4]],np.uint8),pack);refused=False
    except ValueError:refused=True
    checks['incompatible_cap_and_shore_floor_refused']=refused
    checks['limitations_not_promoted_to_terrain_acceptance']=not record['full_stages_run'] and not record['terrain_ready'] and not record['candidates']['installed_in_production_chain'] and all(not w['summary']['terrain_complete'] for w in record['windows'])
    checks['failed_memory_attempt_retained_and_stopped']=not load_json(PKG/'evidence/carrand_source_carry_v2.json')['passed'] and load_json(PKG/'evidence/carrand_source_carry_v2.json')['accounting']['active_processes']==0
    failed=[k for k,v in checks.items() if not v]
    write_new_json(report,dict(passed=not failed,checks={k:bool(v) for k,v in checks.items()},failed=failed,raise_boundary_measurement=edge_metrics,
        scope='Saved source inputs, actual seam reference assignment and native checkpoint replay only. No full terrain-stage, intentional process-crash recovery, final terrain or hydraulic acceptance.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(carry.__file__),)))
