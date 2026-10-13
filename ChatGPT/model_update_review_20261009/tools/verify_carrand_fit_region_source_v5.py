"""Verify and preserve complete source assembly for a northern fit dependency."""
import hashlib
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v4 import bound
from inspect_carrand_driver_preparation_v3 import KEYS, assemble
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum
from carrand_native_land_priority_v2 import NativeLandPriority
from carrand_source_support_v2 import rebase_stage_c
from inspect_carrand_source_support_v1 import member_crops


_prior_cache={}

def prior_fields(control):
    key=control['inputs']['movable_source']['sha256']
    if key not in _prior_cache:_prior_cache[key]=assemble(control)
    return _prior_cache[key]

def worker(report, profile):
    cfg = load_json(profile)
    for ref in cfg['inputs'].values(): bound(ref)
    plan = load_json(bound(cfg['inputs']['plan'])); assert plan['passed']
    b = plan['native_bbox']; shape = (b[1]-b[0], b[3]-b[2])
    with np.load(bound(plan['payload']), allow_pickle=False) as f:
        owned = np.unpackbits(f['packed_source_ownership'], axis=1, count=shape[1], bitorder='little').astype(bool)
    previous = load_json(bound(cfg['inputs']['source'])); previous_fields = prior_fields(previous); pb = previous['native_bbox']
    terrain = SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    base = load_json(bound(cfg['inputs']['background_profile']))
    ledger = load_json(bound(base['inputs']['identities']))
    binding=load_json(bound(base['inputs']['source_binding']))
    source_reader=FinalSourceReader(binding,base['dy_km'],base['dx_km'])
    datum=RegionalDatum(load_json(bound(base['inputs']['datum_binding'])))
    native={}
    for name in ('bank','valley'):
        c=load_json(bound(cfg['inputs']['native_'+name+'_control']));assert c['passed'] and c['approved']
        with np.load(bound(c['payload']),allow_pickle=False) as f:native[name]={k:f[k] for k in f.files}
    native_target,native_bank,native_valley,native_core=NativeLandPriority(native['bank'],native['valley']).rectangle(b)
    all_plan=load_json(bound(cfg['inputs']['all_plans']));assert all_plan['passed']
    land_by_id=dict(zip([t['id'] for t in plan['tiles']],member_crops(ROOT/binding['inputs']['partition']['path'],'land_final',[t['bbox'] for t in plan['tiles']])))
    seen = np.zeros(shape,bool); out = {}; rows = []; checks = {}; overlap_cells = 0
    extra = ('saral_design_fixed','carrand_selected_water','carrand_island_active','driver_protect','driver_outlets','carrand_effective_water','saral_native_bank_active','saral_native_valley_active','saral_native_land_target_m','saral_native_land_shift_m','saral_native_inner_bank')
    parts = []; total_bytes = 0; peak = 0; seconds = 0.
    for pair in cfg['parts']:
        rr = load_json(bound(pair['receipt'])); doc = load_json(bound(pair['control']))
        assert rr['passed'] and rr['accounting']['active_processes'] == 0 and rr['changed'] == [] and doc['passed']
        assert rr['result']['control'] == pair['control']
        assert doc['inputs']['plan']==cfg['inputs']['all_plans']
        expected = next(p for p in all_plan['parts'] if p['part'] == doc['part'])
        assert [r['id'] for r in doc['tiles']] == [r['id'] for r in expected['tiles']]
        parts.append(pair); seconds += rr['seconds']; peak = max(peak,rr['accounting']['reported_peak_job_memory_bytes'])
        for row in doc['tiles']:
            if row['initial_region']!=plan['initial_region']:continue
            bb = row['bbox']; sl = (slice(bb[0]-b[0],bb[1]-b[0]),slice(bb[2]-b[2],bb[3]-b[2])); prefix = row['id']+'_'
            with np.load(bound(row['payload']),allow_pickle=False) as f: a = {k:f[k] for k in f.files}
            checks[prefix+'registration_and_nonoverlap'] = list(a['native_bbox']) == bb and not bool(seen[sl].any())
            seen[sl] = True
            for key in KEYS+extra:
                if key not in out: out[key] = np.empty(shape,a[key].dtype)
                assert out[key].dtype == a[key].dtype and a[key].shape == (bb[1]-bb[0],bb[3]-bb[2])
                out[key][sl] = a[key]
            checks[prefix+'finite_start_and_reference'] = bool(np.isfinite(a['z_start']).all() and np.isfinite(a['carrand_reference_m']).all())
            checks[prefix+'dry_floors_preserved'] = bool((a['z_start'] >= a['carrand_minimum_land_height_m']-.002).all())
            yy,xx = np.mgrid[bb[0]:bb[1],bb[2]:bb[3]]; yy=yy.ravel();xx=xx.ravel(); samples=[]
            for k in range(0,len(yy),1024): samples.append(terrain.sample_native(yy[k:k+1024],xx[k:k+1024]))
            physical={key:np.concatenate([v[key] for v in samples]).reshape(a['z_start'].shape)
                for key in ('kind','feature_id','water_m','solid_m','depth_m','bank_contributors','valley_grade_applied')}
            wet=physical['kind']==1; island=physical['kind']==2; water_fixed=wet|island
            core=native_core[sl];active=native_bank[sl]|native_valley[sl];target_land=native_target[sl];fixed=water_fixed|core
            checks[prefix+'approved_fixed_masks_exact'] = np.array_equal(wet,a['carrand_selected_water']) and np.array_equal(island,a['carrand_island_active']) and np.array_equal(fixed,a['saral_design_fixed'])
            checks[prefix+'physical_values_exact'] = all(np.array_equal(a[k][water_fixed],physical[v][water_fixed],equal_nan=True)
                for k,v in (('carrand_water_surface_m','water_m'),('carrand_water_bed_m','solid_m'),('carrand_water_depth_m','depth_m'),('carrand_water_feature_id','feature_id')))
            target=np.where(wet,physical['water_m'],physical['solid_m']).astype(np.float32)
            target=target.astype(np.float64);target[core]=target_land[core]
            checks[prefix+'fixed_source_and_reference_exact'] = np.array_equal(a['z_start'][fixed],target[fixed]) and np.array_equal(a['carrand_reference_m'][fixed],target[fixed])
            checks[prefix+'fixed_routing_semantics'] = bool(a['driver_protect'][fixed].all()) and bool(a['driver_outlets'][wet].all()) and not bool(a['driver_outlets'][island|core].any())
            checks[prefix+'complete_native_land_masks']=np.array_equal(a['saral_native_bank_active'],native_bank[sl]) and np.array_equal(a['saral_native_valley_active'],native_valley[sl]) and np.array_equal(a['saral_native_inner_bank'],core)
            checks[prefix+'all_native_land_targets_exact']=np.array_equal(a['carrand_reference_m'][active],target_land[active]) and np.array_equal(a['saral_native_land_target_m'],target_land,equal_nan=True)
            checks[prefix+'inner_bank_not_water_or_lake']=not bool(a['carrand_effective_water'][core].any()) and not bool(a['lake_id'][core].any())
            # Rebuild the unmodified complete-context source, then replay the
            # established datum carry and independent absolute target equations.
            raw,_=source_reader.rectangle(bb);support=datum.rectangle(bb)
            dry=land_by_id[row['id']]&~np.isin(raw['cls'],(0,1,2,3))&(raw['lake_id']==0)&~wet&~island
            support.update(eligible_land=dry&(support['blend_weight']>0),selected_water=wet,water_surface_m=physical['water_m'],minimum_land_height_m=a['carrand_minimum_land_height_m'],binding=base['inputs']['datum_binding'])
            before,_=rebase_stage_c(raw,raw['reference'],raw['cls'],support)
            delta=np.zeros(active.shape);delta[active]=target_land[active]-before['carrand_reference_m'][active].astype(float)
            reference=before['carrand_reference_m'].astype(float);reference[active]=target_land[active];reference[island]=physical['solid_m'][island]
            checks[prefix+'full_reference_exact']=np.array_equal(reference,a['carrand_reference_m'])
            for key,domain in (('z_start',np.ones(active.shape,bool)),('ceiling',np.isfinite(before['ceiling'])),('upl_mean',raw['upl_type']>0),('upl_peak',raw['upl_type']>0),('lone_target',raw['lone_target']>0),('canyon_base',raw['canyon_h']>0)):
                expected=before[key].astype(float);use=active&domain;expected[use]+=delta[use]
                if key=='z_start':expected[core]=target_land[core];expected[island]=physical['solid_m'][island]
                checks[prefix+key+'_complete_absolute_carry']=np.array_equal(expected,a[key])
            for key in ('u_shape','k_mult','d_mult','acc_crit_km2','family','upl_type','upl_group','lem_extra','protect','outlets','pass_col','canyon_h'):
                checks[prefix+key+'_relative_exact']=np.array_equal(raw[key],a[key])
            checks[prefix+'land_shift_exact']=np.array_equal(delta,a['saral_native_land_shift_m'])
            finite=np.isfinite(a['ceiling']);checks[prefix+'planetary_ceiling_met']=bool((a['ceiling'][finite]<=8424).all())
            del raw,before,support
            lake=a['legacy_lake_id'].astype(np.int32).copy();lake[water_fixed]=0
            for r in ledger['named_lakes']: lake[wet&(physical['feature_id']==r['feature_code'])]=r['reserved_production_lake_id']
            for r in ledger['intermediate_basin_reservations']: lake[wet&(a['carrand_water_body_code']==r['basin_code'])]=r['reserved_production_lake_id']
            checks[prefix+'separate_lake_identity_exact'] = np.array_equal(lake,a['lake_id']) and np.array_equal(lake,a['carrand_lake_id'])
            overlap=[max(bb[0],pb[0]),min(bb[1],pb[1]),max(bb[2],pb[2]),min(bb[3],pb[3])]
            if overlap[0]<overlap[1] and overlap[2]<overlap[3]:
                old_sl=(slice(overlap[0]-pb[0],overlap[1]-pb[0]),slice(overlap[2]-pb[2],overlap[3]-pb[2]))
                new_sl=(slice(overlap[0]-bb[0],overlap[1]-bb[0]),slice(overlap[2]-bb[2],overlap[3]-bb[2]))
                for key in KEYS:
                    checks[prefix+'shared_'+key+'_exact'] = np.array_equal(previous_fields[key][old_sl],a[key][new_sl],equal_nan=True)
                overlap_cells+=(overlap[1]-overlap[0])*(overlap[3]-overlap[2])
            rows.append(row);total_bytes+=row['payload']['bytes']
    del previous_fields
    dom=~out['driver_protect']&(out['u_shape']>0)&(np.isin(out['cls'],(4,5,6,11))|out['lem_extra'])
    labels,_=ndi.label(ndi.distance_transform_edt(~dom)<=4,np.ones((3,3),bool))
    ids=np.unique(labels[owned]); selected=dom&np.isin(labels,ids)
    checks.update(complete_source_buffer_covered=bool(seen.all()),all_scheduled_tiles_once=sorted(r['id'] for r in rows)==sorted(r['id'] for r in plan['tiles']),
        one_positive_current_source_component=len(ids)==1 and ids[0]>0,
        actual_numeric_source_ownership_exact=np.array_equal(selected,owned),
        owned_count_exact=int(owned.sum())==plan['source_owned_cells'],
        fixed_controls_not_owned=not bool((owned&out['saral_design_fixed']).any()),
        shared_source_overlap_fully_checked=overlap_cells==max(0,min(b[1],pb[1])-max(b[0],pb[0]))*max(0,min(b[3],pb[3])-max(b[2],pb[2])))
    arrays={k:v for k,v in out.items() if k in KEYS}
    arrays.update({k:v for k,v in out.items() if k.startswith('saral_native_')})
    arrays.update(saved_own=owned,fixed=out['saral_design_fixed'],wet=out['carrand_selected_water'],island=out['carrand_island_active'],
                  driver_protect=out['driver_protect'],driver_outlets=out['driver_outlets'],effective_water=out['carrand_effective_water'],native_bbox=np.asarray(b))
    fields={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(np.ascontiguousarray(v)).cast('B')).hexdigest()) for k,v in arrays.items()}
    payload=report.parent/'CARRAND_FIT_REGION_COMPLETE_SOURCE_v5.npz'
    with payload.open('xb') as f: np.savez_compressed(f,**arrays)
    dest=report.parent/'CARRAND_FIT_REGION_COMPLETE_SOURCE_v5.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],parts=parts,
        initial_region=plan['initial_region'],native_bbox=b,native_shape=list(shape),complete_source_cells=owned.size,movable_source_cells=int(owned.sum()),
        source_domain_cells_in_buffer=int(dom.sum()),unrelated_buffer_source_cells=int((dom&~owned).sum()),
        shared_prior_source_cells=overlap_cells,shared_prior_fields=list(KEYS),fixed_water_cells=int(out['carrand_selected_water'].sum()),
        fixed_island_cells=int(out['carrand_island_active'].sum()),source_tiles=rows,source_tile_bytes=total_bytes,
        fields=fields,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),export_seconds=seconds,peak_export_memory_bytes=peak,
        complete_numeric_source_serialized=True,full_driver_prepared=False,whole_fits_complete=False,terrain_grown=False,
        native_bank_control=cfg['inputs']['native_bank_control'],native_valley_control=cfg['inputs']['native_valley_control'],fixed_inner_bank_cells=int(native_core.sum()),bank_controls=int(native_bank.sum()),valley_controls=int(native_valley.sum()),held_pass_dependencies=plan.get('held_pass_dependencies',[]),saddle_preparation_pending=plan.get('saddle_preparation_pending',False),source_ownership_stage='after_approved_inner_bank_exclusion_before_D47_held_saddles',actual_growth_ownership_verified=False,
        scope='All pre-saddle source-buffer cells serialized, with independent complete coverage, source-stage ownership, every physical control and separate lake-ID checks. All twenty prior source fields match throughout any actual overlap; disjoint buffers are allowed. Other source fields inherit the unchanged bound and previously verified complete-context reader. Held-saddle effects and resulting actual erosion ownership remain unapplied. Full driver preparation still needs complete nonlocal operands and actual working-grid/resource proof; no additional erosion or fitting has run.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
