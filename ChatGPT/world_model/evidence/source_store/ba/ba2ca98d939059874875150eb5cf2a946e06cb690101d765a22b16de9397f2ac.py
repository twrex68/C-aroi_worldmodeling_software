"""Independently reproduce prepared fit sets from masks and global group maps."""
import numpy as np
from carrand_bounded_job_v1 import ROOT, load_json, file_identity, write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report, profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    candidate=load_json(bound(cfg['inputs']['candidate']))
    assert candidate['passed'] and candidate['prepared_membership_inventory_complete']
    support=load_json(bound(candidate['inputs']['fit_support']))
    post=load_json(bound(support['inputs']['postpass']))
    with np.load(bound(post['payloads']['group']),allow_pickle=False) as f:group=f['upl_group']
    with np.load(bound(post['payloads']['type']),allow_pickle=False) as f:kind=f['upl_type']
    h,w=group.shape
    with np.load(bound(support['payload']),allow_pickle=False) as f:
        planned=np.unpackbits(f['packed_complete_fit_group_membership'],axis=1,count=w,bitorder='little').astype(bool)
    with np.load(bound(candidate['payload']),allow_pickle=False) as f:
        ids=f['native_index'];saved_group=f['source_group'];saved_type=f['source_type'];saved_region=f['initial_growth_region']
        excluded_ids=f['excluded_source_index'];extra_ids=f['added_prepared_index'];unresolved=f['unresolved_source_index']
    assert np.all(np.diff(ids)>0)
    selected=np.asarray([r['group'] for r in support['selected_group_records']])
    assert np.array_equal(saved_group,group.ravel()[ids]) and np.array_equal(saved_type,kind.ravel()[ids])
    total_owned=0;verified_regions=[];all_checks=[];excluded_observations=[]
    for row in candidate['regions']:
        prep=load_json(bound(row['preparation']));b=prep['native_bbox'];region=row['initial_region']
        sl=(slice(*b[:2]),slice(*b[2:]))
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:
            own=f['owned'];prot=f['driver_protect']
        y,x=np.nonzero(own)
        native=(y+b[0])*w+x+b[2]
        use=(kind.ravel()[native]>0)&np.isin(group.ravel()[native],selected)
        actual=native[use]
        expected=ids[saved_region==region]
        checks=dict(exact_sorted_members=np.array_equal(actual,expected),
            count_matches=int(use.sum())==row['selected_fit_cells'],
            no_protected_cell_owned=not bool(prot[own].any()),
            prepared_count_matches=int(own.sum())==prep['owned_cells']==row['owned_cells'])
        all_checks.extend(checks.values());total_owned+=len(native)
        verified_regions.append(dict(initial_region=region,checks=checks,prepared_fit_cells=len(actual)))
        # Resolve the few excluded source members against each covering region,
        # requiring actual protection everywhere rather than OR-ing reasons.
        ey,ex=excluded_ids//w,excluded_ids%w
        inside=(ey>=b[0])&(ey<b[1])&(ex>=b[2])&(ex<b[3])
        for index in excluded_ids[inside]:
            yy,xx=int(index//w-b[0]),int(index%w-b[2])
            excluded_observations.append(dict(native_index=int(index),initial_region=region,
                protected=bool(prot[yy,xx]),owned=bool(own[yy,xx])))
    # Read the physical controls directly from the northern sparse background.
    northern=next(r for r in candidate['regions'] if r['initial_region']==4)
    source=load_json(bound(northern['source']));physical=[]
    for row in source['background_tiles']:
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            native=f['native_index'];matches=np.isin(native,excluded_ids)
            if not matches.any():continue
            for j in np.flatnonzero(matches):
                physical.append(dict(native_index=int(native[j]),
                    selected_water=bool(f['carrand_selected_water'][j]),
                    island=bool(f['carrand_island_active'][j]),
                    design_fixed=bool(f['saral_design_fixed'][j]),source_class=int(f['cls'][j])))
    pids=np.flatnonzero(planned)
    actual_missing=np.setdiff1d(pids,ids,assume_unique=True)
    actual_extra=np.setdiff1d(ids,pids,assume_unique=True)
    group_checks=[]
    for row in candidate['groups']:
        g=row['group'];use=saved_group==g
        rr,cc=np.unique(saved_region[use],return_counts=True)
        record=[dict(initial_region=int(r),prepared_cells=int(c)) for r,c in zip(rr,cc)]
        group_checks.append(dict(group=g,passed=record==row['growth_regions'] and int(use.sum())==row['actual_prepared_cells']))
    checks=dict(all67_prepared_masks_independently_reproduced=len(verified_regions)==67 and all(all_checks),
        all51_group_region_counts_reproduced=len(group_checks)==51 and all(r['passed'] for r in group_checks),
        native_groups_and_types_match_independent_full_sheet_maps=True,
        all_owned_counts_reproduced=total_owned==candidate['total_owned_cells'],
        excluded_set_exact=np.array_equal(actual_missing,excluded_ids),
        added_set_exact=np.array_equal(actual_extra,extra_ids),
        no_unexplained_source_members=len(unresolved)==0,
        excluded_members_protected_in_every_covering_preparation=bool(excluded_observations) and all(r['protected'] and not r['owned'] for r in excluded_observations),
        every_excluded_member_has_physical_evidence=sorted(r['native_index'] for r in physical)==excluded_ids.tolist(),
        all_four_exclusions_are_selected_water=len(physical)==4 and all(r['selected_water'] and not r['island'] for r in physical),
        no_whole_fit_or_growth_completion_claimed=not candidate['whole_fits_complete'] and not candidate['raw_growth_complete'])
    checks={k:bool(v) for k,v in checks.items()}
    path=report.parent/'CARRAND_PREPARED_FIT_MEMBERSHIP_VERIFIED_v1.json'
    write_new_json(path,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=verified_regions,
        groups=group_checks,excluded_observations=excluded_observations,excluded_physical_controls=physical,
        native_membership=candidate['payload'],actual_prepared_fit_cells=len(ids),prepared_regions=67,fit_groups=51,
        full_prepared_fit_membership_complete=all(checks.values()),whole_fits_complete=False,raw_growth_complete=False,
        scope='Independent exact set/region/type comparison using all saved prepared ownership masks and full-sheet group/type fields. Four removed source-plan cells are accepted water, protected in every covering preparation. This proves membership, not completion of raw erosion, native return, fit operands/spatial context, final terrain or hydrology.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))))
