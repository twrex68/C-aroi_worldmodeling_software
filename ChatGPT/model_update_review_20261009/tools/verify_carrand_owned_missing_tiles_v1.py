"""Reconcile disjoint owner counts with original groups and verified pilot tiles."""
from collections import defaultdict

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():
        bound(reference)
    census=load_json(bound(cfg['inputs']['owner_census']))
    mapping=load_json(bound(cfg['inputs']['final_tile_map']))
    assert census['passed'] and mapping['passed']
    groups=defaultdict(list)
    for item in mapping['groups']:
        groups[item['tile_id']].append(item)
    rows={row['tile_id']:row for row in census['tiles']}
    assert len(rows)==100 and set(rows)==set(groups)
    checks={}
    checks['exact_group_missing_per_owner']=all(
        row['counts']['missing']==sum(g['outside_support_cells'] for g in groups[tid])
        for tid,row in rows.items())
    checks['affected_group_growth_lower_bound']=all(
        row['counts']['growth']>=sum(g['total_cells'] for g in groups[tid])
        for tid,row in rows.items())
    checks['affected_groups_subset_of_tile']=all(
        {g['group_id'] for g in groups[tid]}.issubset(set(row['group_ids']))
        for tid,row in rows.items())
    checks['global_missing_exact']=sum(row['counts']['missing'] for row in rows.values())==3401922
    checks['disjoint_uplift_partition']=sum(census['totals']['type'+str(code)] for code in range(4))==3401922
    checks['no_owned_missing_type1']=census['totals']['type1']==0
    checks['no_fixed_missing_growth']=census['totals']['saral_fixed']==0
    expected={28:dict(missing=22182,type2=13161),
              32:dict(missing=27121,family18=27121),
              34:dict(missing=20532,type2=11041,type3=1323),
              106:dict(missing=4941,type0=4941),
              110:dict(missing=613,type0=613),
              138:dict(missing=13,type3=13)}
    checks['previously_verified_tile_witnesses']=all(
        all(rows[tid]['counts'][name]==value for name,value in values.items())
        for tid,values in expected.items())
    categories=defaultdict(lambda:dict(tiles=0,missing=0))
    for row in rows.values():
        c=row['counts']
        kinds=tuple(str(code) for code in (1,2,3) if c['type'+str(code)]>0)
        kind='+'.join(kinds) if kinds else 'no_transient_uplift_owned'
        categories[kind]['tiles']+=1
        categories[kind]['missing']+=c['missing']
    assert sum(v['tiles'] for v in categories.values())==100
    assert sum(v['missing'] for v in categories.values())==3401922
    assert all(checks.values()),checks
    control=report.parent/'CARRAND_OWNED_MISSING_TILES_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],checks=checks,
                                owner_uplift_categories=dict(sorted(categories.items())),
                                type0_cells_may_need_neighbor_upland_background=True,
                                planning_only=True,
                                scope='Independent original-group accounting and previously verified pilot witnesses for disjoint missing-cell inventory.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
