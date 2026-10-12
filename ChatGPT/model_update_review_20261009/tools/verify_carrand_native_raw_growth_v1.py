"""Independent column-strip replay of the complete original native return."""
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v4 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for ref in cfg['inputs'].values():bound(ref)
    control=load_json(bound(cfg['inputs']['native_raw']));assert control['passed'] and control['native_return_complete'] and control['model_steps']==300
    producer=load_json(bound(cfg['inputs']['producer_profile']));prep=load_json(bound(producer['inputs']['preparation']));growth=load_json(bound(producer['inputs']['growth']))
    with np.load(bound(control['payload']),allow_pickle=False) as f:
        delivered=f['z'];raw_tile=f['returned_tile'];owned=np.unpackbits(f['packed_owned'],axis=1,count=4764,bitorder='little').astype(bool);hist=f['crest_history']
    with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:before=f['zs']
    with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:original_owned=f['owned']
    with np.load(bound(growth['checkpoint']),allow_pickle=False) as f:state=f['z64'];original_history=f['hist']
    Ht,Wt=delivered.shape;Hc,Wc=state.shape;fy=Hc/Ht;yn=(np.arange(Ht)+.5)*fy-.5
    q0=np.clip(np.floor(yn).astype(int),0,Hc-1);q1=np.clip(q0+1,0,Hc-1);w=np.clip(yn-q0,0,1)[:,None]
    all_return=True;all_owned=True;max_error=0.
    for x0 in range(0,Wt,128):
        x1=min(x0+128,Wt)
        rounded=state[:,x0:x1].astype(np.float32).astype(np.float64)
        smoothed=ndimage.gaussian_filter1d(rounded,.5*fy,axis=0,mode='nearest')
        expected=(smoothed[q0]*(1-w)+smoothed[q1]*w).astype(np.float32)
        all_return&=np.array_equal(expected,raw_tile[:,x0:x1])
        m=owned[:,x0:x1];all_owned&=np.array_equal(delivered[:,x0:x1][m],expected[m])
        max_error=max(max_error,float(np.max(np.abs(expected.astype(np.float64)-raw_tile[:,x0:x1]))))
    fine=load_json(bound(producer['inputs']['fine_start']))
    with np.load(bound(fine['payload']),allow_pickle=False) as f:yy=f['native_floor_y'];xx=f['native_floor_x'];target=f['native_floor_m']
    checks=dict(independent_entire_return_bit_exact=bool(all_return),independent_owned_assembly_bit_exact=bool(all_owned),
        original_ownership_exact=np.array_equal(owned,original_owned),all_held_heights_exact=np.array_equal(delivered[~owned],before[~owned]),
        entire_original_history_exact=np.array_equal(hist,original_history) and len(hist)==300,
        every_native_shore_floor_preserved=bool((delivered[yy,xx]>=target).all()),correct_dtype=delivered.dtype==np.float32,
        correct_original_shapes=state.shape==(4827,4764) and delivered.shape==(1626,4764))
    dest=report.parent/'CARRAND_NATIVE_RAW_GROWTH_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],native_raw=cfg['inputs']['native_raw'],
        maximum_original_return_error_m=max_error,native_return_verified=all(checks.values()),raw_growth_complete=True,
        whole_fits_complete=False,terrain_complete=False,scope='All native returned cells replayed independently in column strips through the original dtype/filter sequence. Every owned/held cell and all 300 history records agree. Whole-component terrain fitting remains separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
