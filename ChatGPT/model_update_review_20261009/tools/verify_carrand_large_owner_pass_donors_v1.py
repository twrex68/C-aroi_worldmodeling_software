"""Fresh whole-sheet EDT and source-field check of retained pass donors."""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)
FIELDS=('k_mult','d_mult','acc_crit_km2','family')


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    prior=load_json(bound(cfg['inputs']['pass_donors']))
    full=load_json(bound(cfg['inputs']['full_native_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    contexts={ti:load_json(bound(cfg['inputs'][f'tile{ti}_context'])) for ti in (23,24)}
    assert all(doc['passed'] for doc in (prior,full,domain,*contexts.values()))
    with np.load(bound(domain['payload']),allow_pickle=False) as d:
        initial=d['initial_domain'].copy()
        released=d['pass_released'].copy()
    cls=np.empty(SHAPE,np.uint8)
    covered=np.zeros(SHAPE,bool)
    listings=[]
    for batch in full['groups']:
        listing=load_json(bound(batch['producer_control']))
        listings.append(listing)
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not covered[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                cls[sl]=d['legacy_cls']
            covered[sl]=True
    assert covered.all()
    src=initial & (cls==4)
    assert int(src.sum())==prior['source_pixels']
    _,near=ndimage.distance_transform_edt(~src,return_indices=True)
    results=[]
    with np.load(bound(prior['payload']),allow_pickle=False) as saved:
        assert set(saved.files)=={f'tile{ti}_{key}' for ti in (23,24) for key in
            ('native_index','donor_index',*(f'donor_{name}' for name in FIELDS))}
        for ti in (23,24):
            context=contexts[ti];box=context['native_bbox']
            expected=next(row for row in prior['rows'] if row['tile_id']==ti)
            indices=saved[f'tile{ti}_native_index']
            donors=saved[f'tile{ti}_donor_index']
            assert np.all(indices[1:]>indices[:-1])
            y,x=np.divmod(indices.astype(np.int64),SHAPE[1])
            dy,dx=np.divmod(donors.astype(np.int64),SHAPE[1])
            assert np.all(released[y,x]) and np.all(src[dy,dx])
            assert np.array_equal(near[0,y,x],dy) and np.array_equal(near[1,y,x],dx)
            assert not np.any(released[dy,dx])
            with np.load(bound(context['payload']),allow_pickle=False) as d:
                ly,lx=np.nonzero(d['pass_released'])
                truth=((ly+box[0])*SHAPE[1]+lx+box[2]).astype(indices.dtype)
                assert np.array_equal(indices,truth)
                local_src=initial[box[0]:box[1],box[2]:box[3]] & (d['legacy_cls']==4)
                assert local_src.any()
                _,local_near=ndimage.distance_transform_edt(~local_src,return_indices=True)
                local_donor=((local_near[0,ly,lx]+box[0])*SHAPE[1]
                             +local_near[1,ly,lx]+box[2])
                local_mismatch=int(np.count_nonzero(local_donor!=donors))
            outside=int(((dy<box[0])|(dy>=box[1])|(dx<box[2])|(dx>=box[3])).sum())
            assert int(indices.size)==expected['release_cells']
            assert outside==expected['donor_outside_buffer']
            assert outside>0 if ti==23 else outside==0
            # Compare each saved source operand at the exact whole-sheet donor cell.
            source_values={name:np.empty(indices.size,saved[f'tile{ti}_donor_{name}'].dtype)
                           for name in FIELDS}
            filled=np.zeros(indices.size,bool)
            for listing in listings:
                for tile in listing['tiles']:
                    y0,y1,x0,x1=tile['bbox']
                    selected=np.nonzero((dy>=y0)&(dy<y1)&(dx>=x0)&(dx<x1))[0]
                    if not selected.size:continue
                    assert not filled[selected].any()
                    with np.load(bound(tile['payload']),allow_pickle=False) as d:
                        for name in FIELDS:
                            assert d[name].dtype==source_values[name].dtype
                            source_values[name][selected]=d[name][dy[selected]-y0,dx[selected]-x0]
                    filled[selected]=True
            assert filled.all()
            for name in FIELDS:
                assert np.array_equal(source_values[name],saved[f'tile{ti}_donor_{name}'])
            results.append(dict(tile_id=ti,release_cells=int(indices.size),
                                donor_outside_buffer=outside,
                                local_buffer_donor_mismatches=local_mismatch,
                                every_donor_and_source_field_exact=True))
    control=report.parent/'CARRAND_LARGE_OWNER_PASS_DONORS_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],rows=results,
                                full_sheet_original_donors_reproduced=True,
                                retained_source_fields_exact=True,
                                pre_growth_complete=False,raw_growth_complete=False))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
