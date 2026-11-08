"""Independently re-evaluate original global pass rows against retained row arrays."""
import sys
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from build_carrand_final_growth_domain_v1 import original_pass_function

SHAPE=(7572,8192)
KEYS=('cx','crest','q','gc','Hc','drop','w_app','spur','spur_floor','rim','rim_floor')


def worker(report,profile):
    cfg=load_json(profile)
    for item in cfg['inputs'].values():bound(item)
    source=load_json(bound(cfg['inputs']['full_native_control']))
    original=load_json(bound(cfg['inputs']['pass_rows_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    assert source['passed'] and original['passed'] and domain['passed']
    fields={key:np.empty(SHAPE,dtype) for key,dtype in (
        ('cls',np.uint8),('protect',bool),('pcol',bool),('z_rec',np.float32),
        ('zs',np.float32),('u',np.float32),('extra',bool),('upl',np.uint8),('fixed',bool))}
    seen=np.zeros(SHAPE,bool)
    for group in source['groups']:
        listing=load_json(bound(group['producer_control']))
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];part=np.s_[y0:y1,x0:x1]
            assert not seen[part].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                assert d['native_bbox'].tolist()==tile['bbox']
                for key,source_key in (
                    ('cls','legacy_cls'),('protect','driver_protect'),
                    ('pcol','pass_col'),('z_rec','carrand_reference_m'),
                    ('zs','z_start'),('u','u_shape'),('extra','lem_extra'),
                    ('upl','upl_type'),('fixed','saral_design_fixed')):
                    fields[key][part]=d[source_key]
            seen[part]=True
    assert seen.all()
    sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
    import cearoi_s12_sheet_geom_v2 as geom
    sheet=geom.sheet_geom('lp',*SHAPE)
    fn=original_pass_function(bound(cfg['inputs']['driver_source']).read_text(encoding='utf-8'))
    rows=fn(fields['cls'],fields['protect'],fields['pcol'],fields['z_rec'],fields['zs'],sheet,0,0)
    assert len(rows)==22
    initial=(~fields['protect'] & (fields['u']>0) &
             (np.isin(fields['cls'],(4,5,6,11))|fields['extra']))
    rel=np.zeros(SHAPE,bool);crest=np.zeros(SHAPE,bool);held=np.zeros(SHAPE,bool)
    expected={item['id']:item for item in original['selected_rows']}
    checked=[]
    for row in rows:
        if row['skip']:continue
        box=row['bs'];released=row['cx'] & ~row['crest']
        rel[box]|=released
        crest[box]|=row['crest']
        spur=row['spur'] & initial[box] & ~held[box] & ~rel[box]
        held[box]|=spur
        rim=row['rim'] & initial[box] & ~held[box] & ~rel[box] & ~crest[box]
        rim&=fields['upl'][box]==0
        held[box]|=rim
        if row['id'] not in expected:continue
        e=expected[row['id']]
        assert row['bbox']==e['bbox'] and row['mode']==e['mode']
        with np.load(bound(e['payload']),allow_pickle=False) as saved:
            assert saved['native_bbox'].tolist()==row['bbox']
            assert set(saved.files)==set(KEYS)|{'native_bbox','released','applied_spur','applied_rim'}
            for key in KEYS:
                a,b=saved[key],row[key]
                same=np.array_equal(a,b,equal_nan=True) if np.issubdtype(a.dtype,np.inexact) else np.array_equal(a,b)
                assert same,(row['id'],key)
            assert np.array_equal(saved['released'],released)
            assert np.array_equal(saved['applied_spur'],spur)
            assert np.array_equal(saved['applied_rim'],rim)
        assert (int(released.sum()),int(row['crest'].sum()),int(spur.sum()),int(rim.sum()))==(
            e['released'],e['crest'],e['applied_spur'],e['applied_rim'])
        checked.append(int(row['id']))
    assert checked==[16,19,20,21,22]
    final=(initial|rel)&~crest&~held&~fields['fixed']
    with np.load(bound(domain['payload']),allow_pickle=False) as saved:
        for name,actual in (('pass_released',rel),('pass_crest',crest),
                            ('pass_held_spur_rim',held),('final_domain',final)):
            assert np.array_equal(saved[name],actual),name
    control=report.parent/'CARRAND_LARGE_OWNER_PASS_ROWS_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,selected_rows=checked,fields_compared=list(KEYS),
                                complete_original_global_pass_reexecution=True,
                                final_domain_rechecked=True,raw_growth_complete=False,
                                inputs=cfg['inputs']))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
