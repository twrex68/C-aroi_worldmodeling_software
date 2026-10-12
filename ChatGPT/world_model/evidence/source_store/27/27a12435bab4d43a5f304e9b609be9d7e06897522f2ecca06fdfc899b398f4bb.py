"""Independent physical/identity checks on reopened carried source arrays.

Reads one field at a time; does not rerun the producer or use its reported gates.
Complete source mountains are not complete driver groups or final terrain.
"""
import ast
import gc
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from adopt_saral_feature_cuts_v2 import read
from carrand_lake_identity_v1 import migrate

PROFILE = PKG/'profiles/carrand_contact_carry_verified_v1.json'


def opened(ref):
    assert file_identity(ROOT/ref['path'])['sha256'] == ref['sha256']
    return np.load(ROOT/ref['path'], allow_pickle=False)


def worker(report):
    cfg = load_json(PROFILE)
    docs = {k: read(v) for k, v in cfg['inputs'].items()}
    checks = {}; metrics = []; targets = []
    ledger = docs['identities']; support = docs['support']
    ids = [r['reserved_production_lake_id'] for r in ledger['named_lakes']+ledger['intermediate_basin_reservations']]
    checks['all_eight_reserved_lakes_unique_and_above_legacy_namespace'] = len(set(ids)) == 8 and min(ids) > ledger['legacy_max_id']
    # Distinguish every named lake, the four pools, C4, another flowing reach,
    # unrelated legacy lakes and land raised out of the old merged lake.
    old = np.array([1,1,1,3,1,1,1,1,1,1,2,4,5,1], np.int32)
    kind = np.array([1]*10+[0,0,0,2], np.int8)
    feature = np.array([1,2,3,4]+[5]*6+[0]*4, np.int16)
    north = np.array([0]*4+[11,12,13,15,14,2001]+[0]*4, np.int32)
    migrated = migrate(old,kind,feature,north,ledger)
    checks['namespace_fixture_named_pools_flows_unrelated_and_island'] = np.array_equal(migrated['lake_id'], np.array(ids+[0,0,2,4,5,0]))
    checks['namespace_fixture_keeps_flowing_body_identity'] = np.array_equal(migrated['water_body_code'][4:10], north[4:10])
    try:
        migrate(np.array([1]),np.array([0]),np.array([0]),np.array([0]),ledger)
        checks['unsupported_replaced_lake_cell_refused'] = False
    except ValueError:
        checks['unsupported_replaced_lake_cell_refused'] = True
    calibration = read(support['inputs']['calibration'])
    with opened(calibration['payload']) as f:
        index=f['native_plain_index']; values=f['native_plain_datum_m']; genuine=f['genuine_plain_control']
    cb=calibration['bbox']; width=cb[3]-cb[2]
    controls_y=index//width+cb[0]; controls_x=index%width+cb[2]
    unchanged=('u_shape','k_mult','acc_crit_km2','d_mult','family','protect','glacial','upl_type','upl_group',
               'hole_enclosed','lem_extra','pass_col','outlets','fjord_intensity','canyon_trunk','canyon_h',
               'region_m','region_id','lone_stamp_label','inventory_land_label','pass_donor_y','pass_donor_x',
               'stamp_base_nominal_rise_m','stamp_base_applied_rise_m')
    for domain_key in ('carried_1','carried_2'):
        row=docs[domain_key]; name=row['id']; b=row['bbox']; prefix=name+'_'
        sr=next(r for r in support['domains'] if r['id']==name)
        before=next(r for r in docs['source']['domains'] if r['id']==name)
        wr=next(r for r in docs['water']['domains'] if r['id']==name)
        with opened(row['payload']) as out, opened(before['payload']) as src, opened(sr['payload']) as pack, opened(wr['payload']) as water:
            wet=water['kind']==1; feature_id=water['feature_id']; land=pack['eligible_land']
            plain=out['carrand_plain_active']; feature=land&~plain; active=land|wet
            shift=out['carrand_feature_shift_m']; start=out['z_start']; ref=out['carrand_reference_m']; floor=out['carrand_minimum_land_height_m']
            lake=out['carrand_lake_id']; body=out['carrand_water_body_code']
            checks[prefix+'registered_source_and_payload'] = np.array_equal(out['native_bbox'],b) and b==sr['bbox']==before['bbox']==wr['bbox']
            checks[prefix+'legacy_ids_and_reference_retained'] = np.array_equal(out['legacy_lake_id'],src['legacy_lake_id']) and np.array_equal(out['legacy_reference_m'],src['reference_m'])
            checks[prefix+'relative_process_and_protection_fields_unchanged'] = all(np.array_equal(out[k],src[k],equal_nan=True) for k in unchanged)
            checks[prefix+'water_ownership_from_current_reader'] = np.array_equal(out['carrand_selected_water'],wet) and np.array_equal(out['carrand_water_feature_id'],feature_id) and not np.any(wet&land)
            checks[prefix+'physical_water_and_submerged_bed_exact'] = np.array_equal(out['carrand_water_surface_m'][wet],water['water_m'][wet]) and np.array_equal(out['carrand_water_bed_m'][wet],water['solid_m'][wet])
            checks[prefix+'positive_separate_water_depth'] = bool(np.all(out['carrand_water_surface_m'][wet]>out['carrand_water_bed_m'][wet]))
            checks[prefix+'water_source_datums_at_declared_float32_precision'] = np.array_equal(start[wet],water['water_m'][wet].astype(start.dtype)) and np.array_equal(ref[wet],water['water_m'][wet].astype(ref.dtype))
            checks[prefix+'wet_cells_protected_from_uplift'] = bool(out['protect'][wet].all() and np.all(out['u_shape'][wet]==0))
            for item in ledger['named_lakes']:
                mask=wet&(feature_id==item['feature_code'])
                if not mask.any(): continue
                checks[prefix+item['lake'].split('.')[-1]+'_distinct_id_and_selected_surface'] = bool(np.all(lake[mask]==item['reserved_production_lake_id']) and np.all(water['water_m'][mask]==item['surface_m']))
            north=wet&(feature_id==5)
            checks[prefix+'flowing_reaches_not_lakes'] = bool(np.all(lake[north]==0) and np.all(body[north]>0) and sr['intermediate_pool_cells']==0)
            checks[prefix+'current_lake_id_only_on_water'] = not bool(np.any((lake>0)&~wet))
            checks[prefix+'no_stale_merged_lake_id_on_water'] = not bool(np.any(np.isin(lake[wet],[r['legacy_lake_id'] for x in ledger['named_lakes'] for r in x['source_legacy_ids']])))
            checks[prefix+'dry_floor_met_by_source_and_reference'] = bool(np.all(start[land]>=floor[land]-.002) and np.all(ref[land]>=floor[land]-.002))
            checks[prefix+'plain_feature_ownership_exclusive'] = not bool(np.any(plain&((src['upl_type']>0)|src['lem_extra']|np.isin(src['cls'],(4,5,6)))))
            take=(controls_y>=b[0])&(controls_y<b[1])&(controls_x>=b[2])&(controls_x<b[3])
            cy=controls_y[take]-b[0]; cx=controls_x[take]-b[2]; selected_plain=plain[cy,cx]
            target=pack['target_base_m']; blend=pack['blend_weight']
            checks[prefix+'exact_latest_native_control_values'] = np.array_equal(target[cy,cx],values[take].astype(target.dtype))
            full=selected_plain&(blend[cy,cx]==1)&(floor[cy,cx]<=values[take])
            checks[prefix+'full_weight_plain_controls_land_at_selected_values'] = np.array_equal(start[cy[full],cx[full]],values[take][full].astype(start.dtype)) and np.array_equal(ref[cy[full],cx[full]],values[take][full].astype(ref.dtype))
            checks[prefix+'classified_genuine_controls_not_flattening_features'] = not bool(np.any(plain[cy,cx]&~genuine[take]))
            checks[prefix+'no_unintended_datum_lowering_of_features'] = bool(np.all(shift[feature]>=0))
            checks[prefix+'outside_support_source_heights_exact'] = np.array_equal(start[~active],src['z_start'][~active]) and np.array_equal(ref[~active],src['reference_m'][~active])
            absolute_domains={'z_start':feature,'ceiling':feature,'upl_mean':feature&(src['upl_type']>0),'upl_peak':feature&(src['upl_type']>0),'lone_target':feature&(src['lone_target']>0),'canyon_base':feature&(src['canyon_h']>0)}
            largest_error=0.
            for key, mask in absolute_domains.items():
                old=src[key]; new=out[key]; mask=mask&np.isfinite(old)
                err=float(np.max(np.abs((new[mask].astype(float)-old[mask].astype(float))-shift[mask]),initial=0))
                largest_error=max(largest_error,err)
                checks[prefix+key+'_same_absolute_datum_increment']=err<.002
                checks[prefix+key+'_no_unrelated_cell_changes']=np.array_equal(new[~active],old[~active],equal_nan=True)
                del old,new
            checks[prefix+'reference_moves_with_feature_targets'] = bool(np.max(np.abs(ref[feature].astype(float)-src['reference_m'][feature].astype(float)-shift[feature]),initial=0)<.002)
            ceiling=out['ceiling']; fin=feature&np.isfinite(ceiling)
            checks[prefix+'source_absolute_heights_below_planet_cap']=bool(np.all(ceiling[fin]<=8424) and np.all(start[feature]<=8424))
            labels=out['lone_stamp_label']
            for label,cells,box in ((100,2978,[1461,1518,3967,4035]),(103,5621,[1533,1617,4274,4380]),(108,1670,[1554,1597,3997,4046])):
                m=labels==label
                if not m.any(): continue
                yy,xx=np.nonzero(m); actual=[int(yy.min()+b[0]),int(yy.max()+b[0]+1),int(xx.min()+b[2]),int(xx.max()+b[2]+1)]
                checks[prefix+'complete_original_mountain_'+str(label)]=int(m.sum())==cells and actual==box
                targets.append(dict(label=label,cells=int(m.sum()),bbox=actual,source_start_max_m=float(start[m].max()),source_ceiling_max_m=float(ceiling[m].max()),final_summit_clearance_proven=False))
            metrics.append(dict(id=name,cells=int(wet.size),wet_cells=int(wet.sum()),plain_cells=int(plain.sum()),feature_cells=int(feature.sum()),
                                current_floor_cells=int(np.isfinite(floor).sum()),native_control_cells=int(take.sum()),plain_control_cells=int(selected_plain.sum()),
                                full_weight_plain_control_cells=int(full.sum()),largest_absolute_shift_rounding_error_m=largest_error,
                                source_pass_start_above_ceiling_cells=int(np.count_nonzero((out['pass_col']>0)&np.isfinite(ceiling)&(start>ceiling)))))
        del wet,feature_id,land,plain,feature,active,shift,start,ref,floor,lake,body,target,blend,ceiling,labels
        gc.collect()
    checks['all_three_complete_source_mountains_retained']=sorted(r['label'] for r in targets)==[100,103,108]
    assert all(checks.values()),{k:v for k,v in checks.items() if not v}
    dest=report.parent/'CARRAND_CONTACT_CARRY_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,domains=metrics,source_mountains=targets,
        scope='Independent reopened-array checks of current source datums, physical beds, distinct identities and original complete mountain support. Namespace edge cases are fixtures; only Wuran/Osul and flowing reaches occur in these cores. This is not whole-system identity migration, current summit clearance, complete driver groups or downstream terrain/hydrology proof.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))


if __name__=='__main__':
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts'); seen=set(); queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=tuple(sorted(seen))))
