"""Resolve uplift and family subtypes in every affected v48 growth box."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def intersects(a,b):
    return a[0]<b[1] and a[1]>b[0] and a[2]<b[3] and a[3]>b[2]


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    mapping=load_json(bound(cfg['inputs']['final_tile_map']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    args=load_json(bound(cfg['inputs']['inherited_args']))['sheets']['lp']['driver']['args']
    assert all(doc['passed'] for doc in (full,mapping,domain))
    assert '--pass-saddles' in args and '--family-rough' in args
    assert args[args.index('--family-rough-v')+1]=='2'
    assert '--erod-bands' not in args and '--small-cell-case' not in args
    shape=(7572,8192)
    upl=np.empty(shape,np.uint8);fam=np.empty(shape,np.uint8)
    filled=np.zeros(shape,bool)
    for batch in full['groups']:
        control=load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not filled[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as s:
                upl[sl]=s['upl_type'];fam[sl]=s['family']
            filled[sl]=True
    assert filled.all()
    with np.load(bound(domain['payload']),allow_pickle=False) as d:
        growth=d['final_domain'];fixed=d['saral_fixed']
        pass_edits={k:d[k] for k in ('pass_released','pass_crest','pass_held_spur_rim')}
    rows=[]
    for tile in mapping['affected_tile_boxes']:
        box=tile['bbox'];sl=np.s_[box[0]:box[1],box[2]:box[3]]
        g=growth[sl];u=upl[sl];f=fam[sl]
        pass_overlap=[r['id'] for r in domain['passes'] if not r['skip'] and intersects(box,r['bbox'])]
        upland_types={str(t):int((g&(u==t)).sum()) for t in (1,2,3)}
        family_types={str(t):int((g&(u==0)&(f==t)).sum()) for t in (3,5,18)}
        line=dict(tile_id=tile['tile_id'],bbox=box,group_ids=tile['group_ids'],
                  growth_cells_in_buffer=int(g.sum()),
                  upland_types=upland_types,family_rough_types=family_types,
                  transient_upland_cells=int((g&(u>0)).sum()),
                  family_rough_cells=int((g&(u==0)&np.isin(f,(3,5,18))).sum()),
                  fixed_saral_cells=int(fixed[sl].sum()),
                  pass_edit_cells=sum(int(mask[sl].sum()) for mask in pass_edits.values()),
                  overlapping_active_pass_ids=pass_overlap)
        line['inert_pre_growth_path']=(line['transient_upland_cells']==0 and
            line['family_rough_cells']==0 and line['fixed_saral_cells']==0 and
            line['pass_edit_cells']==0 and not pass_overlap)
        rows.append(line)
    assert len(rows)==mapping['affected_tiles']==100
    assert all(sum(r['upland_types'].values())==r['transient_upland_cells'] for r in rows)
    assert all(sum(r['family_rough_types'].values())==r['family_rough_cells'] for r in rows)
    simple=[r for r in rows if r['inert_pre_growth_path']]
    missing_by_tile={t['tile_id']:0 for t in rows}
    for group in mapping['groups']:
        missing_by_tile[group['tile_id']]+=group['outside_support_cells']
    assert sum(missing_by_tile.values())==mapping['outside_support_cells']==3401922
    assert next(r for r in rows if r['tile_id']==106)['inert_pre_growth_path']
    summary=dict(affected_tiles=len(rows),inert_pre_growth_tiles=len(simple),
                 inert_pre_growth_missing_cells=sum(missing_by_tile[r['tile_id']] for r in simple),
                 active_pre_growth_tiles=len(rows)-len(simple),
                 active_pre_growth_missing_cells=sum(missing_by_tile[r['tile_id']] for r in rows if not r['inert_pre_growth_path']),
                 all_missing_cells=sum(missing_by_tile.values()))
    summary['upland_types_in_affected_buffers']={str(t):sum(r['upland_types'][str(t)] for r in rows) for t in (1,2,3)}
    summary['family_rough_types_in_affected_buffers']={str(t):sum(r['family_rough_types'][str(t)] for r in rows) for t in (3,5,18)}
    control=report.parent/'CARRAND_FINAL_MISSING_TILE_CLASSIFICATION_v2.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],summary=summary,tiles=rows,
                                source_tile_coverage_complete=True,
                                original_driver_argument_gate_checked=True,
                                inert_class_is_planning_only=True,
                                full_raw_complement_complete=False,
                                scope='Operator activation inventory for exact final driver boxes; no numerical starts or raw growth certified by this classification.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
