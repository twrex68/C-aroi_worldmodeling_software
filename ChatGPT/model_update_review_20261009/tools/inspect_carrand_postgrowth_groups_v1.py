"""Actual prepared-tile fit membership, separate from global source-plan counts."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound
from inspect_carrand_driver_preparation_v3 import assemble


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['source']));prep=load_json(bound(cfg['inputs']['preparation']));support=load_json(bound(cfg['inputs']['fit_support']))
    assert source['passed'] and prep['passed'] and prep['full_driver_prepared'] and support['passed']
    arrays=assemble(source)
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:owned=f['owned'];protect=f['driver_protect'];upl_tr=f['upl_tr']
    current=owned & (arrays['upl_type']>0)
    eligible=~protect & (arrays['u_shape']>0) & (np.isin(arrays['cls'],(4,5,6,11))|arrays['lem_extra'])
    planned={r['group']:r for r in support['selected_group_records']};b=prep['native_bbox']
    records=[]
    for ident in np.unique(arrays['upl_group'][current]):
        group=int(ident);m=current & (arrays['upl_group']==ident);yy,xx=np.where(m)
        all_in_tile=eligible & (arrays['upl_type']>0) & (arrays['upl_group']==ident)
        p=planned.get(group)
        pb=p['bbox'] if p else None
        whole_bbox=bool(pb and pb[0]>=b[0] and pb[1]<=b[1] and pb[2]>=b[2] and pb[3]<=b[3])
        records.append(dict(group=group,types=np.unique(arrays['upl_type'][m]).tolist(),owned_prepared_cells=int(m.sum()),
            eligible_cells_in_entire_saved_tile=int(all_in_tile.sum()),unrelated_held_eligible_cells=int((all_in_tile&~owned).sum()),
            owned_bbox=[int(yy.min()+b[0]),int(yy.max()+b[0]+1),int(xx.min()+b[2]),int(xx.max()+b[2]+1)],
            source_plan_cells=p['cells'] if p else None,source_plan_bbox=pb,source_plan_bbox_contained=whole_bbox,
            source_count_minus_owned=p['cells']-int(m.sum()) if p else None,
            source_count_equals_owned=bool(p and p['cells']==int(m.sum())),
            full_prepared_group_membership_certified=False,whole_fit_ready=False))
    yy,xx=np.where(owned);indices=(yy+b[0])*8192+xx+b[2]
    payload=report.parent/'CARRAND_POSTGROWTH_GROUP_MEMBERSHIP_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=indices,source_group=arrays['upl_group'][owned],source_type=arrays['upl_type'][owned],cls=arrays['cls'][owned],prepared_upland_clock=upl_tr[owned],native_bbox=np.asarray(b))
    checks=dict(original_prepared_ownership_exact=np.array_equal(owned,arrays['saved_own']),
        owned_cells_eligible=bool(eligible[owned].all()),no_physical_water_or_island_owned=not bool((owned&(arrays['wet']|arrays['island'])).any()),
        grouped_upland_cell_total_exact=sum(r['owned_prepared_cells'] for r in records)==int(current.sum()),
        owned_indices_unique=len(np.unique(indices))==2383909,all_owned_groups_in_required_source_plan=all(r['source_plan_cells'] is not None for r in records),
        whole_groups_not_falsely_certified=all(not r['whole_fit_ready'] for r in records))
    missing=[r for r in support['selected_group_records'] if r['group'] not in {x['group'] for x in records}]
    dest=report.parent/'CARRAND_POSTGROWTH_GROUPS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),native_bbox=b,owned_cells=int(owned.sum()),owned_upland_cells=int(current.sum()),
        owned_non_upland_cells=int((owned&~current).sum()),owned_groups=records,required_source_groups_absent_from_owned_tile=missing,
        required_source_group_count=len(planned),owned_group_count=len(records),absent_group_count=len(missing),
        source_plan_groups_with_matching_owned_count=sum(r['source_count_equals_owned'] for r in records),
        full_prepared_fit_membership_complete=False,whole_fits_complete=False,
        scope='Exact membership inventory on the independently verified native owned tile. Global source-plan counts are comparison baselines, not substitutes for actual complete prepared-domain membership or raw growth. Unrelated eligible cells in this tile are held, not solved. All full-fit admissions remain closed pending their complete support proof.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
