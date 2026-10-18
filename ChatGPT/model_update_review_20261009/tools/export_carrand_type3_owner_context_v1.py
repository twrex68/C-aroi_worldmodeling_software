"""Export a selected complete type-3-only original driver owner from native tiles."""
import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    mapping=load_json(bound(cfg['inputs']['final_tile_map']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    raw=load_json(bound(cfg['inputs']['raw_control']))
    census=load_json(bound(cfg['inputs']['owner_census']))
    assert all(r['passed'] for r in (full,mapping,domain,raw,census))
    ti=int(cfg['selection']['tile_id'])
    expected=[int(v) for v in cfg['selection']['group_ids']]
    row=next(r for r in mapping['affected_tile_boxes'] if r['tile_id']==ti)
    counts=next(r for r in census['tiles'] if r['tile_id']==ti)
    box=[int(v) for v in row['bbox']]
    assert box==counts['native_bbox'] and row['group_ids']==expected==counts['group_ids']
    need=int(counts['counts']['missing'])
    assert need>0 and need==counts['counts']['growth']==counts['counts']['type3']
    assert counts['counts']['type2']==counts['counts']['type1']==0
    assert counts['counts']['pass_released']==counts['counts']['saral_fixed']==0
    groups=[g for g in mapping['groups'] if g['tile_id']==ti]
    assert [g['group_id'] for g in groups]==expected
    assert sum(g['total_cells'] for g in groups)==need
    assert all(g['inside_support_cells']==0 for g in groups)
    height,width=box[1]-box[0],box[3]-box[2]
    filled=np.zeros((height,width),bool)
    fields=None;contributors=[]
    for batch in full['groups']:
        control=load_json(bound(batch['producer_control']))
        for tile in control['tiles']:
            y0,y1,x0,x1=tile['bbox']
            iy0,iy1=max(y0,box[0]),min(y1,box[1])
            ix0,ix1=max(x0,box[2]),min(x1,box[3])
            if iy0>=iy1 or ix0>=ix1:continue
            dest=np.s_[iy0-box[0]:iy1-box[0],ix0-box[2]:ix1-box[2]]
            source=np.s_[iy0-y0:iy1-y0,ix0-x0:ix1-x0]
            assert not filled[dest].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as saved:
                assert saved['native_bbox'].tolist()==tile['bbox']
                if fields is None:
                    fields={key:np.empty((height,width),saved[key].dtype)
                            for key in saved.files if key!='native_bbox'}
                assert set(fields)==set(saved.files)-{'native_bbox'}
                for key in fields:fields[key][dest]=saved[key][source]
            filled[dest]=True
            contributors.append(tile['payload'])
    assert fields is not None and len(fields)==60 and filled.all()
    with np.load(bound(domain['payload']),allow_pickle=False) as saved:
        final=saved['final_domain'][box[0]:box[1],box[2]:box[3]].copy()
        edits={key:saved[key][box[0]:box[1],box[2]:box[3]]
               for key in ('pass_released','pass_crest','pass_held_spur_rim','saral_fixed')}
    assert int(final.sum())==need and np.all(fields['upl_type'][final]==3)
    assert not any(mask.any() for mask in edits.values())
    with np.load(bound(raw['payload']),allow_pickle=False) as saved:
        sparse=saved['native_index']
    yy,xx=np.mgrid[box[0]:box[1],box[2]:box[3]]
    idx=(yy*SHAPE[1]+xx).ravel()
    pos=np.searchsorted(sparse,idx)
    found=pos<len(sparse)
    found[found]=sparse[pos[found]]==idx[found]
    assert not found.any()
    assert np.array_equal(fields['driver_protect'],fields['protect']|fields['saral_design_fixed'])
    assert not (final&fields['driver_protect']).any()
    payload=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_CONTEXT_v1.npz'
    with payload.open('xb') as stream:
        np.savez_compressed(stream,**fields,final_domain=final,native_bbox=np.array(box,np.int32))
    control=report.parent/f'CARRAND_TYPE3_OWNER_{ti:04d}_CONTEXT_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],selection=cfg['selection'],
                                tile_id=ti,group_ids=expected,native_bbox=box,
                                counts=dict(final_domain=need,source_fields=60,source_tiles=len(contributors)),
                                contributors=contributors,full_source_coverage=True,
                                pass_edits_absent=True,all_owner_growth_outside_sparse_support=True,
                                independent_source_check_pending=True,raw_growth_complete=False,
                                payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                                scope='Current native source/final-domain owner export only; no original pre-growth or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
