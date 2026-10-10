"""Independent monolithic engine comparison and saved-state recovery checks."""
from pathlib import Path
import io
import json
import numpy as np
from scipy import ndimage as ndi
from PIL import Image, ImageDraw, ImageFont

import carrand_evolution_v2 as pilot
from carrand_evolution_v2 import ROOT, PKG, file_identity, load_json, write_new_json, read_bound
from world_model.checkpoint import CheckpointStore
import carrand_bounded_job_v1 as bounded

PROFILE = PKG / 'profiles/carrand_evolution_verification_v2.json'


def saved(row, folder):
    journal = CheckpointStore(folder / row['id'], row['signature'], max_blob_bytes=1024*1024, max_entries=8)
    entries = journal.recover()
    if len(entries) != 1 or entries[0] != row['checkpoint']:
        raise ValueError('Numerical checkpoint differs from receipt')
    with np.load(io.BytesIO((folder / row['id'] / entries[0]['blob']['path']).read_bytes()), allow_pickle=False) as a:
        return a['z64'], a['initial_pits'], json.loads(str(a['diagnostics']))


def worker(report):
    cfg = load_json(PROFILE)
    for row in cfg['inputs'].values(): read_bound(row)
    import sys
    sys.path.insert(0,str(ROOT/'ChatGPT/model_update_review_20261009/terrain_candidates_v3'))
    import cearoi_erosion_v8_carrand as engine
    import cearoi_erosion_v7 as legacy
    import carrand_erosion_floor_v1 as floor_kernel
    base_cfg = load_json(read_bound(cfg['inputs']['reference_profile']))
    ref = load_json(read_bound(cfg['inputs']['reference']))
    stopped = load_json(read_bound(cfg['inputs']['interrupted']))
    resumed = load_json(read_bound(cfg['inputs']['resumed']))
    source = load_json(read_bound(base_cfg['inputs']['source_proof']))
    ref_folder = read_bound(cfg['inputs']['reference']).with_suffix('.work')
    int_folder = read_bound(cfg['inputs']['interrupted']).with_suffix('.work')
    res_folder = read_bound(cfg['inputs']['resumed']).with_suffix('.work')
    checks = dict(reference_completed=ref['passed'], resumed_completed=resumed['passed'],
        planned_abrupt_exit=stopped['exit_code']==86 and not stopped['passed'] and stopped['result']['passed'],
        all_jobs_stopped=all(v['accounting']['active_processes']==0 and not v['reason'] and not v['changed'] for v in (ref,stopped,resumed)),
        same_runtime=ref['result']['runtime']==resumed['result']['runtime']==stopped['result']['runtime'],
        all_bound_inputs_unchanged=all(file_identity(ROOT/r['path'])=={k:r[k] for k in ('bytes','sha256')} for r in base_cfg['inputs'].values()))
    rows=[]; panels=[]
    null=True; mono=True; ledgers=True; water=True; held=True; shore=True; pits_match=True; activity=True
    proof_folder = read_bound(base_cfg['inputs']['source_proof']).parent
    for win, row in zip(source['windows'],ref['result']['windows']):
        if win['id']!=row['id']:raise ValueError('Window order')
        z, initial_pits, diagnostics = saved(row,ref_folder)
        fields, original, own, args = pilot.fixture(base_cfg,win)
        start=fields['z_start'];wet=fields['carrand_selected_water']
        # Direct candidate loop, without checkpoint adapter. Null path has an independent installed-engine oracle.
        unbounded=dict(args);unbounded.pop('bed_floor')
        params=dict(args['params'],n_steps=2)
        unbounded['params']=params
        legacy_z,_=legacy.erode(start,**unbounded)
        null_z,_=engine.erode(start,bed_floor=None,**unbounded)
        empty_z,_=engine.erode(start,bed_floor=np.full(start.shape,-np.inf),**unbounded)
        null &= np.array_equal(legacy_z,null_z) and np.array_equal(legacy_z,empty_z)
        direct, direct_report = engine.erode(start, **dict(args,params=dict(args['params'],n_steps=6)))
        mono &= np.array_equal(direct,z.astype(np.float32))
        for rec, crest, saved_rec in zip(direct_report['steps'],direct_report['lem']['records'],diagnostics):
            expected={k:v for k,v in rec.items() if k!='seconds'}
            expected.update(crest)
            ledgers &= expected==saved_rec
        pits_match &= np.array_equal(initial_pits,engine.local_minima(start.astype(float),False).astype(bool)&~args['outlets'])
        held &= np.array_equal(z[~own],start[~own])
        water &= np.array_equal(z[wet],start[wet])
        activity &= bool(np.any(z[own]!=start[own])) if own.any() else np.array_equal(z,start)
        manifest=ROOT/win['support_manifest']['path']
        import carrand_source_support_v2 as carry
        pack=carry.load_pack(manifest,start.shape,(win['bbox'][0],win['bbox'][2]))
        near=np.isfinite(pack['minimum_land_height_m'])
        minimum=float(np.min(z[near]-pack['minimum_land_height_m'][near],initial=np.inf))
        shore &= minimum>=-.002
        rows.append(dict(id=win['id'],steps=6,evolving_cells=int(own.sum()),
                         retained_plain_cells=int(fields['carrand_plain_active'].sum()),
                         min_dry_shore_constraint_margin_m=minimum,
                         rms_evolving_change_m=float(np.sqrt(np.mean((z[own]-start[own])**2))) if own.any() else 0.,
                         max_step_sediment_residual_m_km2=max(abs(d['balance_err']) for d in diagnostics),
                         final_pits=int(direct_report['bed_connectivity']['new_interior_pits_final'])))
        panels.append((win['id'],start,z,wet))
    checks.update(candidate_monolithic_engine_equal=bool(mono),floor_free_paths_equal_installed_engine=bool(null),all_nontiming_step_diagnostics_equal=bool(ledgers),
        original_pit_baselines_saved=bool(pits_match),held_plain_and_boundary_cells_exact=bool(held),
        selected_water_levels_exact=bool(water),sampled_dry_shore_constraints_hold=bool(shore),
        active_features_actually_evolve_and_Saral_is_passive=bool(activity),five_native_windows=len(rows)==5)
    target=next(r for r in ref['result']['windows'] if r['id']==base_cfg['recovery_window'])
    full,p0,hfull=saved(target,ref_folder)
    midway,p1,hmid=saved(stopped['result']['windows'][0],int_folder)
    recovered,p2,hrecovered=saved(resumed['result']['windows'][0],res_folder)
    checks.update(float64_state_preserved=all(a.dtype==np.float64 for a in (full,midway,recovered)),
        resumed_float64_terrain_bit_exact=np.array_equal(full,recovered),resumed_diagnostics_exact=hfull==hrecovered,
        resumed_pit_baseline_exact=np.array_equal(p0,p1) and np.array_equal(p0,p2),
        interrupted_at_step_three=len(hmid)==3 and len(hfull)==len(hrecovered)==6,
        same_dependency_signature=target['signature']==stopped['result']['windows'][0]['signature']==resumed['result']['windows'][0]['signature'])
    # Measure the old rounded-state boundary on this SAME native evolution.
    win=next(w for w in source['windows'] if w['id']==target['id'])
    _,_,_,args=pilot.fixture(base_cfg,win)
    old,oldrep=engine.erode(midway.astype(np.float32),**dict(args,params=dict(args['params'],n_steps=3)))
    old_difference=dict(changed_delivered_cells=int(np.count_nonzero(old!=full.astype(np.float32))),
                        max_delivered_difference_m=float(np.max(np.abs(old.astype(float)-full.astype(np.float32).astype(float)))),
                        interpretation='Restart rounding difference on a six-step window; not a claim of visually significant terrain damage.')
    checks['rounding_gap_measured']=old_difference['changed_delivered_cells']>0
    # Closed-system diffusion with four outgoing faces and unequal cell areas.
    z=np.zeros((3,3),float);z[1,1]=1.
    areas=np.ones(9);areas[4]=2.;floor=np.full((3,3),-np.inf);floor[1,1]=.99
    ones=np.ones(9);zeros=np.zeros(9);prot=np.zeros(9,bool)
    before_mass=float(np.sum(z*areas.reshape(3,3)))
    drep=floor_kernel.diffuse(z,prot,ones,zeros,zeros,ones,areas,ones,1.,1e9,1,floor)
    checks['four_face_donor_bound_holds']=abs(z[1,1]-.99)<1e-12 and drep['diffusion_limited_faces']==4
    checks['diffusion_conserves_unequal_cell_volume']=abs(np.sum(z*areas.reshape(3,3))-before_mass)<1e-12 and abs(drep['diffusion_volume_residual_m_km2'])<1e-12
    checks['diffusion_never_adds_boundary_material']=np.all(z>=0) and drep['diffusion_withheld_m_km2']>0
    # Serial downstream-first incision: the donor must see the bounded receiver.
    heights=np.array([2.,1.,0.]);bottom=np.array([1.9,.9,-np.inf]);area=np.array([2.,1.,3.])
    crep=floor_kernel.incise(np.array([2,1,0]),np.array([1,2,-1]),heights,np.ones(3),np.ones(3),np.zeros(3,bool),np.ones(3),.5,1000.,np.zeros(3),bottom,area)
    checks['incision_respects_each_floor']=np.array_equal(heights,np.array([1.9,.9,0.])) and crep['incision_limited_cells']==2
    checks['floor_is_active_in_actual_Carrand_run']=sum(d.get('incision_limited_cells',0) for r in ref['result']['windows'] for d in r['diagnostics'])>0
    checks['native_diffusion_volume_closes']=max(abs(d.get('diffusion_volume_residual_m_km2',0)) for r in ref['result']['windows'] for d in r['diagnostics'])<1e-5
    checks['native_sediment_ledger_closes_to_report_precision']=all(d['balance_err']==0 for r in ref['result']['windows'] for d in r['diagnostics'])
    checks['conflicting_initial_bed_refused']=False
    try:engine.erode(np.zeros((3,3)),bed_floor=np.ones((3,3)),geom={k:np.ones((3,3)) for k in ('gyy','gxy','gyx','gxx','area_km2')},protect=np.zeros((3,3)),outlets=np.ones((3,3),bool))
    except ValueError as exc:checks['conflicting_initial_bed_refused']='Initial terrain' in str(exc)
    checks['wrong_checkpoint_dependency_refused']=False
    try:CheckpointStore(ref_folder/target['id'],'0'*64,max_blob_bytes=1024*1024,max_entries=8).recover()
    except Exception as exc:checks['wrong_checkpoint_dependency_refused']='signature' in str(exc)
    checks['scope_flags_honest']=all(not v['result']['full_stage_execution'] and not v['result']['fresh_stage_c'] and not v['result']['terrain_adopted'] for v in (ref,resumed,stopped))
    # Compact scientific diagnostic: same elevation palette within each pair.
    image=Image.new('RGB',(1510,760),'#f2f0ea');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',19)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',15)
    title=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',27)
    draw.text((25,15),'CARRAND SYSTEM | actual erosion-loop pilot',fill='#182d34',font=title)
    draw.text((25,52),'Dry-shore constraints act inside erosion; six steps, held window edges. Initial and evolved maps share each local scale.',fill='#44525a',font=small)
    for i,(name,before,after,wet) in enumerate(panels):
        x=25+297*i
        draw.text((x,95),name.replace('_',' ').title(),fill='#182d34',font=font)
        lo=float(min(before.min(),after.min()));hi=float(max(before.max(),after.max()))
        for j,z in enumerate((before,after)):
            f=np.clip((z-lo)/max(hi-lo,1),0,1)
            rgb=np.stack((.29+.51*f,.39+.40*f,.31+.39*f),-1)
            gy,gx=np.gradient(z.astype(float));shade=np.clip(.90+(.5*gx-.7*gy)/max(hi-lo,1)*1.8,.55,1.15)
            rgb=np.clip(rgb*shade[...,None],0,1);rgb[wet]=[.16,.39,.49]
            tile=Image.fromarray(np.uint8(rgb*255)).resize((270,270),Image.Resampling.NEAREST)
            y=128+305*j;image.paste(tile,(x,y));draw.text((x,y+274),'Source input' if j==0 else 'After six erosion steps',fill='#44525a',font=small)
        draw.text((x,715),f'{lo:.0f}â€“{hi:.0f} m local colour range',fill='#44525a',font=small)
    image.save(report.with_name('CARRAND_EVOLUTION_v2.png'))
    result=dict(passed=all(checks.values()),checks=checks,windows=rows,rounded_restart_counterexample=old_difference,
        plate=pilot.identity(report.with_name('CARRAND_EVOLUTION_v2.png')),
        recovery_scope='Fresh-process resume after deliberate process exit at a committed step. Fixed-step D8/drain kernel only; no OS reboot or publication-midwrite interruption proof.',
        scope='Historical v20 field with source carry, 128-square native finite windows, fixed held edges. Not fresh C26, full D driver/post-fit, seam/glacial/plain stages, equilibrium or terrain adoption.')
    write_new_json(report,result)


if __name__=='__main__':
    cfg=load_json(PROFILE)
    sources=[Path(pilot.__file__),*[ROOT/r['path'] for r in load_json(read_bound(cfg['inputs']['reference_profile']))['inputs'].values() if r['path'].endswith('.py')]]
    raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=sources))
