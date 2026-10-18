"""Check two independently generated owner noise crops across their overlap."""
import hashlib

import numpy as np

from carrand_bounded_job_v1 import ROOT,file_identity,load_json,write_new_json
from launch_carrand_scoped_worker_v5 import bound

NAMES=('start12','start6','start3','rim6','upland12','upland4')


def digest(array):
    return hashlib.sha256(memoryview(np.ascontiguousarray(array)).cast('B')).hexdigest()


def worker(report,profile):
    cfg=load_json(profile)
    for reference in cfg['inputs'].values():bound(reference)
    a=load_json(bound(cfg['inputs']['tile23_noise']))
    b=load_json(bound(cfg['inputs']['tile24_noise']))
    assert a['passed'] and b['passed']
    assert a['selection']['tile_id']==23 and b['selection']['tile_id']==24
    assert a['original_full_sheet_generator_used'] and b['original_full_sheet_generator_used']
    assert a['all_six_global_hashes_and_moments_match'] and b['all_six_global_hashes_and_moments_match']
    box_a,box_b=a['native_bbox'],b['native_bbox']
    overlap=[max(box_a[0],box_b[0]),min(box_a[1],box_b[1]),
             max(box_a[2],box_b[2]),min(box_a[3],box_b[3])]
    assert overlap[0]<overlap[1] and overlap[2]<overlap[3]
    sa=np.s_[overlap[0]-box_a[0]:overlap[1]-box_a[0],overlap[2]-box_a[2]:overlap[3]-box_a[2]]
    sb=np.s_[overlap[0]-box_b[0]:overlap[1]-box_b[0],overlap[2]-box_b[2]:overlap[3]-box_b[2]]
    rows=[]
    with np.load(bound(a['payload']),allow_pickle=False) as fa,\
         np.load(bound(b['payload']),allow_pickle=False) as fb:
        assert set(fa.files)==set(fb.files)==set(NAMES)|{'native_bbox'}
        assert fa['native_bbox'].tolist()==box_a and fb['native_bbox'].tolist()==box_b
        rec_a={row['name']:row for row in a['fields']}
        rec_b={row['name']:row for row in b['fields']}
        assert set(rec_a)==set(rec_b)==set(NAMES)
        for name in NAMES:
            va,vb=fa[name],fb[name]
            assert va.dtype==vb.dtype==np.float32
            assert va.shape==(box_a[1]-box_a[0],box_a[3]-box_a[2])
            assert vb.shape==(box_b[1]-box_b[0],box_b[3]-box_b[2])
            assert digest(va)==rec_a[name]['crop_sha256']
            assert digest(vb)==rec_b[name]['crop_sha256']
            assert rec_a[name]['global_sha256']==rec_b[name]['global_sha256']
            assert rec_a[name]['driver_mean']==rec_b[name]['driver_mean']
            assert rec_a[name]['driver_std']==rec_b[name]['driver_std']
            assert rec_a[name]['spec']==rec_b[name]['spec']
            assert np.array_equal(va[sa],vb[sb]),name
            rows.append(dict(name=name,overlap_cells=int(va[sa].size),
                             overlap_sha256=digest(va[sa]),
                             global_sha256=rec_a[name]['global_sha256']))
    control=report.parent/'CARRAND_GENERAL_OWNER_NOISE_PAIR_VERIFIED_v1.json'
    write_new_json(control,dict(passed=True,inputs=cfg['inputs'],
                                overlap_bbox=overlap,overlap_cells=(overlap[1]-overlap[0])*(overlap[3]-overlap[2]),
                                fields=rows,checks=dict(all_six_saved_crops_match_controls=True,
                                                        global_seed_hashes_and_moments_match=True,
                                                        all_six_overlap_values_exact=True),
                                original_pre_growth_complete=False,raw_growth_complete=False,
                                scope='Independent saved-crop and overlap proof for two original noise exports; no pre-growth or erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=control.relative_to(ROOT).as_posix(),
                                                        **file_identity(control))))
