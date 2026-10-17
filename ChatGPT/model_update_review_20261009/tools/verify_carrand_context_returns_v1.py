"""Independently reconstruct complete context returns, fixed restoration and ownership."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));working=load_json(bound(cfg['inputs']['working_inputs']))
    expected_ids={r['initial_region'] for r in working['regions']}
    assert candidate['passed'] and len(candidate['regions'])==51 and expected_ids=={r['initial_region'] for r in candidate['regions']}
    rows=[];all_ids=[];checks={};repairs=0
    for row in candidate['regions']:
        doc=load_json(bound(row['control']));g=load_json(bound(doc['inputs']['growth']));fine=load_json(bound(doc['inputs']['fine_grid']))
        prep=load_json(bound(doc['inputs']['preparation']));source=load_json(bound(doc['inputs']['source']))
        assert doc['passed'] and g['raw_growth_complete'] and g['completed_steps']==g['inherited_total_steps']
        assert fine['inputs']['preparation']==doc['inputs']['preparation'] and prep['inputs']['regional_source']==doc['inputs']['source']
        box=prep['native_bbox'];sb=source['native_bbox'];sl=(slice(box[0]-sb[0],box[1]-sb[0]),slice(box[2]-sb[2],box[3]-sb[2]))
        assert sb[0]<=box[0]<box[1]<=sb[1] and sb[2]<=box[2]<box[3]<=sb[3]
        with np.load(bound(source['payload']),allow_pickle=False) as f:
            target=f['z_start'][sl].astype(np.float32);water=f['wet'][sl];island=f['island'][sl];bank=f['saral_native_inner_bank'][sl]
            bank_target=f['saral_native_land_target_m'][sl];floor=f['carrand_minimum_land_height_m'][sl]
        fixed=water|island|bank
        with np.load(bound(prep['payloads']['primary']),allow_pickle=False) as f:start=f['zs']
        with np.load(bound(prep['payloads']['secondary']),allow_pickle=False) as f:own=f['owned'];protect=f['driver_protect'];outlets=f['driver_outlets']
        with np.load(bound(fine['start_payload']),allow_pickle=False) as f:model_start=f['z_start'];ry=f['repair_native_y'];rx=f['repair_native_x'];rz=f['repair_native_start_m']
        with np.load(bound(g['final_checkpoint']),allow_pickle=False) as f:
            delivered=f['z64'].astype(np.float32).astype(np.float64);assert int(f['done'])==g['inherited_total_steps'] and int(f['stopped'])==-1
        h,w=start.shape;hm,wm=delivered.shape;assert wm==w
        fy=hm/h;coord=(np.arange(h,dtype=np.float64)+.5)*fy-.5;lo=np.clip(np.floor(coord).astype(np.int64),0,hm-1);hi=np.minimum(lo+1,hm-1);q=np.clip(coord-lo,0,1)
        smooth=gaussian_filter1d(delivered,.5*fy,axis=0,mode='nearest')
        expected=(smooth[lo]*(1-q[:,None])+smooth[hi]*q[:,None]).astype(np.float32)
        original=expected.copy()
        if len(ry):
            increments=gaussian_filter1d(delivered-model_start.astype(np.float64),.5*fy,axis=0,mode='nearest')
            expected[ry,rx]=(rz.astype(np.float64)+increments[lo[ry],rx]*(1-q[ry])+increments[hi[ry],rx]*q[ry]).astype(np.float32)
        expected_restored=np.where(fixed,target,expected).astype(np.float32)
        expected_assembled=np.where(own,expected_restored,start).astype(np.float32)
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            filtered=f['filtered_native_m'];tile=f['tile_native_m'];assembled=f['assembled_native_m'];ids=f['native_owned_index'];savedbox=f['native_bbox']
            savedown=np.unpackbits(f['packed_owned'],axis=1,count=w,bitorder='little').astype(bool);fi=f['native_floor_index'];fm=f['native_floor_m']
        y,x=np.nonzero(own);native_ids=(y+box[0])*8192+x+box[2];constrained=own&np.isfinite(floor)
        repair=np.zeros((h,w),bool);repair[ry,rx]=True
        regional=dict(full_return_exact=np.array_equal(filtered,expected),full_restoration_exact=np.array_equal(tile,expected_restored),full_ownership_merge_exact=np.array_equal(assembled,expected_assembled),
            original_elsewhere=np.array_equal(filtered[~repair],original[~repair]),repair_native_start_exact=np.array_equal(rz,start[ry,rx]),repair_only_owned_floor=bool(constrained[ry,rx].all()),
            native_registration=np.array_equal(savedbox,box) and assembled.shape==tuple(prep['native_shape']),native_float32=all(a.dtype==np.float32 for a in (filtered,tile,assembled)),
            exact_owned_support=np.array_equal(ids,native_ids) and np.array_equal(savedown,own) and len(ids)==prep['owned_cells'],
            exact_floor_support=np.array_equal(fi,np.flatnonzero(constrained)) and np.array_equal(fm,floor[constrained]),
            all_floors_preserved=bool((assembled[constrained]>=floor[constrained]).all()),fixed_preserved=np.array_equal(assembled[fixed],target[fixed]),
            every_unowned_value_exact=np.array_equal(assembled[~own],start[~own]),no_fixed_owned=not bool((own&(fixed|protect)).any()),
            banks_exact=np.array_equal(assembled[bank],bank_target[bank].astype(np.float32)) and bool(protect[bank].all()) and not bool(outlets[bank].any()))
        prefix='region_%03d_'%row['initial_region'];checks.update({prefix+k:bool(v) for k,v in regional.items()})
        rows.append(dict(initial_region=row['initial_region'],passed=all(regional.values()),owned_cells=len(ids),repair_cells=len(ry)));all_ids.append(ids);repairs+=len(ry)
    ids=np.concatenate(all_ids)
    checks['all51_regions_verified']=len(rows)==51 and all(r['passed'] for r in rows)
    checks['native_ownership_unique']=len(np.unique(ids))==len(ids)
    checks['exact_registered_repair_count']=repairs==7
    dest=report.parent/'CARRAND_CONTEXT_NATIVE_RETURNS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,native_owned_cells=len(ids),repair_cells=repairs,
        raw_native_returns_verified=all(checks.values()),whole_fits_complete=False,terrain_complete=False,
        scope='Independent direct Gaussian/linear reconstruction and localized increment at the registered seven cells; source arrays read directly, without producer or return helper. Fixed controls, every native value, ownership and shore floors verified across51 completed contexts. No whole fitting or hydrology claim.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
