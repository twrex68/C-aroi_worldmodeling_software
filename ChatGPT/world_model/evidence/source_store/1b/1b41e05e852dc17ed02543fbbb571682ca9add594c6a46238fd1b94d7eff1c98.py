"""Independently check native return, held controls and sparse ownership mapping."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));assert candidate['passed']
    membership=load_json(bound(cfg['inputs']['prepared_membership']))
    with np.load(bound(membership['native_membership']),allow_pickle=False) as f:
        all_idx=f['native_index'];all_region=f['initial_growth_region']
    closed=load_json(bound(cfg['inputs']['closed_contexts']))
    assert closed['passed'] and closed['preparation_inputs_complete']
    original_owners={r['initial_region']:r for r in closed['regions']}
    assert len(original_owners)==59
    rows=[];all_owned=[]
    for row in candidate['regions']:
        doc=load_json(bound(row['control']));assert doc['passed']
        growth=load_json(bound(doc['inputs']['growth']));prep=load_json(bound(doc['inputs']['preparation']))
        source=load_json(bound(doc['inputs']['source']));b=prep['native_bbox'];sb=source['native_bbox']
        sl=(slice(b[0]-sb[0],b[1]-sb[0]),slice(b[2]-sb[2],b[3]-sb[2]))
        with np.load(bound(source['payload']),allow_pickle=False) as f:
            original=f['z_start'][sl].astype(np.float32);water=f['wet'][sl];islands=f['island'][sl]
            banks=f['saral_native_inner_bank'][sl];bank_targets=f['saral_native_land_target_m'][sl]
            native_floor=f['carrand_minimum_land_height_m'][sl]
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:zs=f['zs']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];protect=f['driver_protect'];outlet=f['driver_outlets']
        with np.load(bound(doc['inputs']['final_checkpoint']),allow_pickle=False) as f:
            state=f['z64'];done=int(f['done']);stopped=int(f['stopped'])
        h,w=own.shape;hm,wm=state.shape;assert wm==w
        fy=hm/h;coord=(np.arange(h,dtype=np.float64)+.5)*fy-.5
        lo=np.clip(np.floor(coord).astype(np.int64),0,hm-1);hi=np.minimum(lo+1,hm-1)
        frac=np.clip(coord-lo,0,1)[:,None]
        delivered=state.astype(np.float32).astype(np.float64)
        filtered=ndimage.gaussian_filter1d(delivered,.5*fy,axis=0,mode='nearest')
        expected=(filtered[lo]*(1-frac)+filtered[hi]*frac).astype(np.float32)
        fixed=water|islands|banks
        expected_restored=np.where(fixed,original,expected).astype(np.float32)
        expected_assembled=np.where(own,expected_restored,zs).astype(np.float32)
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            saved_filter=f['filtered_native_m'];saved_tile=f['tile_native_m'];saved_raw=f['assembled_native_m']
            saved_own=np.unpackbits(f['packed_owned'],axis=1,count=w,bitorder='little').astype(bool)
            saved_idx=f['native_owned_index'];saved_bbox=f['native_bbox'];floor_idx=f['native_floor_index'];floor_m=f['native_floor_m']
        yy,xx=np.nonzero(own);ids=(yy+b[0])*8192+xx+b[2];all_owned.append(ids)
        expected_idx=all_idx[all_region==doc['initial_region']]
        owner=original_owners[doc['initial_region']];ob=owner['native_bbox']
        with np.load(bound(owner['payload']),allow_pickle=False) as f:
            assert f['native_bbox'].tolist()==ob
            oy,ox=np.nonzero(f['saved_own'])
        original_owned=(oy+ob[0])*8192+ox+ob[2]
        assert len(original_owned)==owner['owned_cells']

        constraint=own&np.isfinite(native_floor);margin=saved_raw[constraint].astype(np.float64)-native_floor[constraint]
        # Explicit positive stencil sum also checks the operator without calling
        # the producer's AST adapter or its return helper. Include every floor.
        sample=np.unique(np.concatenate((np.linspace(0,h*w-1,min(256,h*w),dtype=np.int64),np.flatnonzero(constraint))))
        sy,sx=sample//w,sample%w;sig=.5*fy;radius=int(4*sig+.5)
        offsets=np.arange(-radius,radius+1);weights=np.exp(-.5/(sig*sig)*offsets**2);weights/=weights.sum()
        direct=np.zeros(len(sample),np.float64)
        for off,weight in zip(offsets,weights):
            direct+=weight*(delivered[np.clip(lo[sy]+off,0,hm-1),sx]*(1-frac[sy,0])+
                            delivered[np.clip(hi[sy]+off,0,hm-1),sx]*frac[sy,0])
        sample_error=np.abs(direct-saved_filter.ravel()[sample].astype(np.float64))
        ulp=np.abs(np.spacing(saved_filter.ravel()[sample])).astype(np.float64)
        checks=dict(every_original_additional_owner_exact=np.array_equal(ids,original_owned),
            original_full_native_operator_exact=np.array_equal(saved_filter,expected),
            fixed_restore_exact=np.array_equal(saved_tile,expected_restored),
            full_ownership_assembly_exact=np.array_equal(saved_raw,expected_assembled),
            sample_stencil_within_native_rounding=bool((sample_error<=.5*ulp+1e-8).all()),
            native_grid_registered=np.array_equal(saved_bbox,b) and saved_raw.shape==own.shape,
            every_stored_array_float32=saved_filter.dtype==saved_tile.dtype==saved_raw.dtype==np.float32,
            ownership_mask_and_indices_exact=np.array_equal(saved_own,own) and np.array_equal(saved_idx,ids),
            native_fit_membership_exact=np.array_equal(np.intersect1d(ids,expected_idx,assume_unique=True),expected_idx),
            fixed_water_islands_banks_exact=np.array_equal(saved_raw[fixed],original[fixed]),
            unrelated_buffer_cells_exact=np.array_equal(saved_raw[~own],zs[~own]),
            no_fixed_cell_owned=not bool((fixed&own).any()),
            dry_banks_remain_protected_nonoutlets=bool(protect[banks].all()) and not bool(outlet[banks].any()),
            bank_heights_exact=np.array_equal(saved_raw[banks],bank_targets[banks].astype(np.float32)),
            floor_support_and_values_exact=np.array_equal(floor_idx,np.flatnonzero(constraint)) and np.array_equal(floor_m,native_floor[constraint]),
            every_native_shore_floor_retained=bool((margin>=0).all()),
            actual_full_schedule_used=done==growth['completed_steps']==growth['inherited_total_steps']==600 and stopped==-1)
        rows.append(dict(initial_region=doc['initial_region'],passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},
            control=row['control'],payload=doc['payload'],owned_cells=len(ids),fit_cells=len(expected_idx),
            physical_water_cells=int(water.sum()),island_cells=int(islands.sum()),inner_bank_cells=int(banks.sum()),
            native_floor_cells=int(constraint.sum()),native_floor_margin_min_m=float(margin.min()) if margin.size else None,
            stencil_samples=len(sample),maximum_stencil_rounding_error_m=float(sample_error.max()),
            filtered_fixed_cells_restored=int(np.count_nonzero(saved_filter[fixed]!=original[fixed]))))
    ids=np.concatenate(all_owned)
    previous_ref=cfg['inputs']['previous_returns'];proof_ref=cfg['inputs']['previous_returns_verified']
    prior_ids=[];prior_regions=[];prior_batches=[];visited=set();expected_prior_count=0
    while previous_ref:
        assert previous_ref['sha256'] not in visited;visited.add(previous_ref['sha256'])
        previous=load_json(bound(previous_ref));previous_proof=load_json(bound(proof_ref))
        assert previous['passed'] and previous_proof['passed'] and previous_proof['inputs']['candidate']==previous_ref
        batch_count=0
        for row in previous['regions']:
            with np.load(bound(row['payload']),allow_pickle=False) as f:old_ids=f['native_owned_index']
            prior_ids.append(old_ids);batch_count+=len(old_ids);prior_regions.append(row['initial_region'])
        assert batch_count==previous['native_owned_cells']
        expected_prior_count+=batch_count
        prior_batches.append(dict(candidate=previous_ref,verification=proof_ref,owned_cells=batch_count))
        previous_ref=previous['inputs'].get('previous_returns');proof_ref=previous['inputs'].get('previous_returns_verified')
    prior_ids=np.concatenate(prior_ids)
    assert len(prior_ids)==expected_prior_count==len(np.unique(prior_ids))
    assert len(prior_regions)==len(set(prior_regions)) and not np.intersect1d(ids,prior_ids).size
    checks=dict(all59_original_additional_regions_present={r['initial_region'] for r in rows}==set(original_owners),
        all28670_additional_owned_cells_present=len(ids)==28670,
        all_returned_regions_independently_verified=len(rows)==len(cfg['regions']) and all(r['passed'] for r in rows),
        all_native_owned_indices_distinct=len(np.unique(ids))==len(ids),
        disjoint_from_previously_verified_native_returns=True,
        completed_owned_count_reproduced=len(ids)==candidate['native_owned_cells'],
        all_present_shore_constraints_exercised=sum(r['native_floor_cells'] for r in rows)==sum(r['native_floor_cells'] for r in candidate['regions']),
        no_full_system_completion_claimed=not candidate['whole_native_assembly_complete'] and not candidate['whole_fits_complete'])
    dest=report.parent/'CARRAND_NATIVE_RETURNS_VERIFIED_v4.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        independent_regional_checks=sum(len(r['checks']) for r in rows),native_owned_cells=len(ids),
        native_fit_cells=sum(r['fit_cells'] for r in rows),raw_native_returns_verified=all(checks.values()),
        prior_native_owned_cells=len(prior_ids),combined_native_owned_cells=len(prior_ids)+len(ids),
        prior_batches=prior_batches,prior_regions=prior_regions,combined_regions=prior_regions+[r['initial_region'] for r in rows],
        constraint_counts=dict(shore=sum(r['native_floor_cells'] for r in rows),water=sum(r['physical_water_cells'] for r in rows),islands=sum(r['island_cells'] for r in rows),inner_banks=sum(r['inner_bank_cells'] for r in rows)),
        whole_native_assembly_complete=False,whole_fits_complete=False,terrain_complete=False,
        scope='Fresh-process complete-array comparison of the requested finished regions against the original dtype/filter/linear return, fixed restore and ownership merge. Every present shore constraint is included in direct-stencil samples; explicit constraint counts prevent claiming a nonempty proof from an empty set. No unfinished region consumed or terrain adopted.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
