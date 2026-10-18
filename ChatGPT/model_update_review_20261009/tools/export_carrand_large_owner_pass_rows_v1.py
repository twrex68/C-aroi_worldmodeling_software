"""Retain complete original v48 pass rows crossing the two large Carrand owners."""
import sys

import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_final_growth_domain_v1 import original_pass_function

SHAPE=(7572,8192)
SELECTED=(16,19,20,21,22)
ARRAYS=('cx','crest','q','gc','Hc','drop','w_app','spur','spur_floor','rim','rim_floor')


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    prior=load_json(bound(cfg['inputs']['final_domain_control']))
    a=load_json(bound(cfg['inputs']['tile23_context']))
    b=load_json(bound(cfg['inputs']['tile24_context']))
    assert all(item['passed'] for item in (full,prior,a,b))
    assert a['tile_id']==23 and b['tile_id']==24
    fields={key:np.empty(SHAPE,dtype) for key,dtype in (
        ('cls',np.uint8),('protect',bool),('pcol',bool),('z_rec',np.float32),
        ('zs',np.float32),('u',np.float32),('extra',bool),('upl',np.uint8),('fixed',bool))}
    covered=np.zeros(SHAPE,bool)
    for batch in full['groups']:
        control=load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not covered[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as saved:
                assert saved['native_bbox'].tolist()==tile['bbox']
                fields['cls'][sl]=saved['legacy_cls']
                fields['protect'][sl]=saved['driver_protect']
                fields['pcol'][sl]=saved['pass_col']
                fields['z_rec'][sl]=saved['carrand_reference_m'].astype(np.float32)
                fields['zs'][sl]=saved['z_start'].astype(np.float32)
                fields['u'][sl]=saved['u_shape']
                fields['extra'][sl]=saved['lem_extra']
                fields['upl'][sl]=saved['upl_type']
                fields['fixed'][sl]=saved['saral_design_fixed']
            covered[sl]=True
    assert covered.all()
    cls,protect,pcol,z_rec,zs,u,extra,upl,fixed=(fields[key] for key in fields)
    initial=~protect & (u>0) & (np.isin(cls,(4,5,6,11))|extra)
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as SGEO
    nt=SGEO.sheet_geom('lp',*SHAPE)
    geometry=original_pass_function(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    rows=geometry(cls,protect,pcol,z_rec,zs,nt,0,0)
    assert len(rows)==len(prior['passes'])==22
    selected={};records=[]
    rel_all=np.zeros(SHAPE,bool);crest_all=np.zeros(SHAPE,bool);spur_all=np.zeros(SHAPE,bool)
    for row,expected in zip(rows,prior['passes']):
        rid=int(row['id'])
        assert rid==expected['id'] and row['bbox']==expected['bbox']
        assert row['skip']==expected['skip'] and row['mode']==expected['mode']
        if row['skip']:
            continue
        bs=row['bs'];cx=row['cx'];crest=row['crest']
        released=cx & ~crest
        rel_all[bs]|=released
        crest_all[bs]|=crest
        applied_spur=row['spur'] & initial[bs] & ~spur_all[bs] & ~rel_all[bs]
        spur_all[bs]|=applied_spur
        applied_rim=row['rim'] & initial[bs] & ~spur_all[bs] & ~rel_all[bs] & ~crest_all[bs]
        applied_rim&=upl[bs]==0
        spur_all[bs]|=applied_rim
        assert int(released.sum())==expected['released_cells']
        assert int(crest.sum())==expected['crest_cells']
        assert int(applied_spur.sum())==expected['spur_cells']
        assert int(applied_rim.sum())==expected['rim_cells']
        if rid in SELECTED:
            data={key:np.asarray(row[key]).copy() for key in ARRAYS}
            data.update(released=released.copy(),applied_spur=applied_spur.copy(),
                        applied_rim=applied_rim.copy())
            path=report.parent/f'CARRAND_GLOBAL_PASS_{rid:02d}_v1.npz'
            with path.open('xb') as stream:
                np.savez_compressed(stream,native_bbox=np.asarray(row['bbox'],np.int32),**data)
            selected[rid]=dict(id=rid,bbox=row['bbox'],mode=row['mode'],
                               released=int(released.sum()),crest=int(crest.sum()),
                               applied_spur=int(applied_spur.sum()),applied_rim=int(applied_rim.sum()),
                               payload=dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path)))
            records.append(rid)
    assert tuple(records)==SELECTED
    final=(initial|rel_all)&~crest_all&~spur_all
    final&=~fixed
    with np.load(bound(prior['payload']),allow_pickle=False) as saved:
        assert np.array_equal(rel_all,saved['pass_released'])
        assert np.array_equal(crest_all,saved['pass_crest'])
        assert np.array_equal(spur_all,saved['pass_held_spur_rim'])
        assert np.array_equal(final,saved['final_domain'])
    control=report.parent/'CARRAND_LARGE_OWNER_GLOBAL_PASS_ROWS_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],selected_rows=[selected[key] for key in SELECTED],
                                original_full_sheet_pass_geometry_executed=True,
                                all_22_pass_domain_edits_reproduced=True,
                                exact_original_final_domain_reproduced=True,
                                independent_row_check_pending=True,
                                numerical_preparation_complete=False,raw_growth_complete=False,
                                scope='Complete original v48 pass geometry and five selected rich rows; no pass height edits, pre-growth or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
