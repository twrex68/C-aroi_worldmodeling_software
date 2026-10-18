"""Retain exact whole-sheet nearest-range donors for large-owner pass releases."""
import numpy as np
from scipy import ndimage

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

SHAPE=(7572,8192)
FIELD_KEYS=('k_mult','d_mult','acc_crit_km2','family')


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    full=load_json(bound(cfg['inputs']['full_native_control']))
    domain=load_json(bound(cfg['inputs']['final_domain_control']))
    pass_proof=load_json(bound(cfg['inputs']['pass_rows_verified']))
    controls=[load_json(bound(cfg['inputs'][f'tile{ti}_context'])) for ti in (23,24)]
    assert all(doc['passed'] for doc in (full,domain,pass_proof,*controls))
    assert pass_proof['complete_original_global_pass_reexecution']
    with np.load(bound(domain['payload']),allow_pickle=False) as d:
        initial=d['initial_domain'].copy()
        released=d['pass_released'].copy()
    assert initial.shape==released.shape==SHAPE
    cls=np.empty(SHAPE,np.uint8)
    seen=np.zeros(SHAPE,bool)
    groups=[]
    for batch in full['groups']:
        listing=load_json(bound(batch['producer_control']))
        groups.append(listing)
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox'];sl=np.s_[y0:y1,x0:x1]
            assert not seen[sl].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                assert d['native_bbox'].tolist()==tile['bbox']
                cls[sl]=d['legacy_cls']
            seen[sl]=True
    assert seen.all()
    source=initial & (cls==4)
    if not source.any():source=initial.copy()
    assert source.any()
    _,(near_y,near_x)=ndimage.distance_transform_edt(~source,return_indices=True)
    payload={};records=[]
    all_donors=[]
    for ti,control in zip((23,24),controls):
        box=control['native_bbox']
        with np.load(bound(control['payload']),allow_pickle=False) as d:
            assert d['native_bbox'].tolist()==box
            local=d['pass_released']
            assert np.array_equal(local,released[box[0]:box[1],box[2]:box[3]])
            ly,lx=np.nonzero(local)
            y=ly+box[0];x=lx+box[2]
            target=(y*SHAPE[1]+x).astype(np.uint32)
            dy=near_y[y,x];dx=near_x[y,x]
            donor=(dy*SHAPE[1]+dx).astype(np.uint32)
            assert np.all(source[dy,dx]) and np.all(cls[dy,dx]==4)
            assert np.unique(target).size==target.size
            assert int(target.size)==control['counts']['buffered_pass_released']
            inside=(dy>=box[0])&(dy<box[1])&(dx>=box[2])&(dx<box[3])
            prior=released[dy,dx]
            payload[f'tile{ti}_native_index']=target
            payload[f'tile{ti}_donor_index']=donor
            all_donors.append(donor)
            records.append(dict(tile_id=ti,native_bbox=box,release_cells=int(target.size),
                                donor_inside_buffer=int(inside.sum()),
                                donor_outside_buffer=int((~inside).sum()),
                                donor_on_any_pass_release=int(prior.sum()),
                                unique_donors=int(np.unique(donor).size)))
    unique=np.unique(np.concatenate(all_donors)).astype(np.uint32)
    dy,dx=np.divmod(unique.astype(np.int64),SHAPE[1])
    lookup={}
    filled=np.zeros(unique.size,bool)
    for listing in groups:
        for tile in listing['tiles']:
            y0,y1,x0,x1=tile['bbox']
            select=np.nonzero((dy>=y0)&(dy<y1)&(dx>=x0)&(dx<x1))[0]
            if not select.size:continue
            assert not filled[select].any()
            with np.load(bound(tile['payload']),allow_pickle=False) as d:
                for key in FIELD_KEYS:
                    if key not in lookup:lookup[key]=np.empty(unique.size,d[key].dtype)
                    assert lookup[key].dtype==d[key].dtype
                    lookup[key][select]=d[key][dy[select]-y0,dx[select]-x0]
            filled[select]=True
    assert filled.all()
    assert set(lookup)==set(FIELD_KEYS)
    for ti in (23,24):
        ix=np.searchsorted(unique,payload[f'tile{ti}_donor_index'])
        assert np.array_equal(unique[ix],payload[f'tile{ti}_donor_index'])
        for key in FIELD_KEYS:
            payload[f'tile{ti}_donor_{key}']=lookup[key][ix]
    path=report.parent/'CARRAND_LARGE_OWNER_PASS_DONORS_v1.npz'
    with path.open('xb') as stream:np.savez_compressed(stream,**payload)
    control=report.parent/'CARRAND_LARGE_OWNER_PASS_DONORS_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],source_pixels=int(source.sum()),
                                rows=records,full_sheet_original_nearest_source=True,
                                source_fields_retained_pre_pass=True,
                                donor_fields_exact_for_unmodified_sources=all(
                                    row['donor_on_any_pass_release']==0 for row in records),
                                payload=dict(path=path.relative_to(ROOT).as_posix(),
                                             **file_identity(path)),
                                independent_check_pending=True,pre_growth_complete=False,
                                raw_growth_complete=False,
                                scope='Global nearest-range donor indices and pre-pass source values for released pass cells; no pass height edits or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
