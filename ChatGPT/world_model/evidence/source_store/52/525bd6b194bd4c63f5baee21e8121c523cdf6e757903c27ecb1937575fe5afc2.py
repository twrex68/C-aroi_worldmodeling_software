"""Independently audit the four whole-sheet island uplift denominators."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    result=load_json(bound(cfg['inputs']['island_u']))
    source=load_json(bound(cfg['inputs']['full_native_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    assert result['passed'] and source['passed'] and domain['passed']
    expected={int(row['group']):row for row in result['groups']}
    assert sorted(expected)==[25125,25129,25130,25136]
    with np.load(bound(domain['payload']),allow_pickle=False) as d:
        final=d['final_domain'].copy();released=d['pass_released'].copy()
    totals={code:0 for code in expected}
    winners={code:False for code in expected}
    seen=np.zeros(SHAPE,bool)
    for batch in source['groups']:
        listing=load_json(bound(batch['producer_control']))
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];part=np.s_[y0:y1,x0:x1]
            assert not seen[part].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                assert d['native_bbox'].tolist()==tile['bbox']
                for code,proof in expected.items():
                    mask=final[part] & (d['upl_type']==3) & (d['upl_group']==code)
                    if not mask.any():continue
                    values=d['u_shape'][mask].copy()
                    values[released[part][mask]]=np.float32(1e-6)
                    totals[code]+=int(values.size)
                    assert np.isfinite(values).all() and np.all(values<=proof['global_max_u'])
                    native_index=proof['global_max_native_index']
                    yy,xx=divmod(native_index,SHAPE[1])
                    if y0<=yy<y1 and x0<=xx<x1:
                        assert mask[yy-y0,xx-x0]
                        local_value=d['u_shape'][yy-y0,xx-x0]
                        if released[yy,xx]:local_value=np.float32(1e-6)
                        assert float(local_value)==proof['global_max_u']
                        winners[code]=True
            seen[part]=True
    assert seen.all()
    for code,proof in expected.items():
        assert totals[code]==proof['global_cells'] and winners[code]
    control=report.parent/'CARRAND_OWNER24_GLOBAL_ISLAND_U_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                groups=[dict(group=code,cells=totals[code],
                                             no_greater_value_in_full_sheet=True,
                                             winner_source_cell_exact=True) for code in sorted(expected)],
                                independent_full_sheet_maximum_proof=True,
                                pre_growth_complete=False,raw_growth_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
