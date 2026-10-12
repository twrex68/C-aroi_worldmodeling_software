"""Verify complete source coverage and every background water/island cell."""
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    plan=read(cfg['inputs']['plan']);old=read(cfg['inputs']['movable_source']);assert plan['passed'] and old['passed']
    b=plan['native_bbox'];shape=(b[1]-b[0],b[3]-b[2]);seen=np.zeros(shape,bool);checks={};rows=[]
    physical=arrays(plan['payload']);pid=physical['native_index'];physical_seen=np.zeros(len(pid),bool)
    ledger=read(cfg['inputs']['identities']);source_cells=0;source_bytes=0
    for row in old['tiles']:
        a=arrays(row['payload']);ids=a['native_index'];yy,xx=ids//8192-b[0],ids%8192-b[2]
        assert np.all((yy>=0)&(yy<shape[0])&(xx>=0)&(xx<shape[1])) and not seen[yy,xx].any()
        seen[yy,xx]=True;source_cells+=len(ids);source_bytes+=row['payload']['bytes']
    checks['all_existing_movable_source_reverified']=source_cells==2383909
    owns=seen.copy();background=water=island=floors=plain=shifted=0;seconds=0.;peak=0;parts=[]
    for pair in cfg['parts']:
        receipt=read(pair['receipt']);doc=read(pair['control']);assert receipt['passed'] and doc['passed'] and receipt['accounting']['active_processes']==0
        limits=read(cfg['inputs']['ordinary_policy'])['limits'];assert receipt['limits']==limits
        peak=max(peak,receipt['accounting']['reported_peak_job_memory_bytes']);seconds+=receipt['seconds'];parts.append(pair)
        expected_part=next(r for r in plan['parts'] if r['part']==doc['part']);assert [r['id'] for r in doc['tiles']]==[r['id'] for r in expected_part['tiles']]
        for row in doc['tiles']:
            a=arrays(row['payload']);ids=a['native_index'];yy,xx=ids//8192-b[0],ids%8192-b[2];box=row['bbox']
            iy,ix=np.nonzero(~owns[box[0]-b[0]:box[1]-b[0],box[2]-b[2]:box[3]-b[2]])
            wanted=(iy+box[0])*8192+ix+box[2]
            prefix=row['id']+'_';checks[prefix+'exact_complement_membership']=np.array_equal(ids,wanted)
            checks[prefix+'no_duplicate']=not bool(seen[yy,xx].any());seen[yy,xx]=True
            checks[prefix+'registered_fields']=all(v.shape==ids.shape for v in a.values())
            checks[prefix+'finite_heights']=bool(np.isfinite(a['z_start']).all() and np.isfinite(a['carrand_reference_m']).all())
            checks[prefix+'dry_floors_met']=bool(np.all(a['z_start']>=a['carrand_minimum_land_height_m']-.002))
            pos=np.searchsorted(pid,ids);qi=np.flatnonzero(pos<len(pid));qi=qi[pid[pos[qi]]==ids[qi]];pi=pos[qi]
            k=np.zeros(len(ids),np.uint8);k[qi]=physical['kind'][pi];wet=k==1;isl=k==2;physical_seen[pi]=True
            checks[prefix+'physical_masks_exact']=np.array_equal(wet,a['carrand_selected_water']) and np.array_equal(isl,a['carrand_island_active'])
            checks[prefix+'physical_fields_exact']=all(np.array_equal(a[key][qi],physical[pkey][pi],equal_nan=True) for key,pkey in (('carrand_water_surface_m','water_m'),('carrand_water_bed_m','solid_m'),('carrand_water_depth_m','depth_m'),('carrand_water_feature_id','feature_id')))
            target=np.where(physical['kind'][pi]==1,physical['water_m'][pi],physical['solid_m'][pi]).astype(np.float32)
            checks[prefix+'exact_fixed_source_and_reference']=np.array_equal(a['z_start'][qi],target) and np.array_equal(a['carrand_reference_m'][qi],target)
            checks[prefix+'fixed_design_flags_exact']=np.array_equal(a['saral_design_fixed'],wet|isl) and np.array_equal(a['saral_fixed_bank'],isl)
            checks[prefix+'islands_dry_held']=bool(np.all(a['cls'][isl]==12) and np.all(a['protect'][isl]) and not a['lake_id'][isl].any())
            checks[prefix+'nonisland_class_preserved']=np.array_equal(a['cls'][~isl],a['legacy_cls'][~isl])
            expected_lake=a['legacy_lake_id'].astype(np.int32).copy();expected_lake[wet|isl]=0
            for r in ledger['named_lakes']:expected_lake[wet&(a['carrand_water_feature_id']==r['feature_code'])]=r['reserved_production_lake_id']
            for r in ledger['intermediate_basin_reservations']:expected_lake[wet&(a['carrand_water_body_code']==r['basin_code'])]=r['reserved_production_lake_id']
            checks[prefix+'production_lake_ids_exact']=np.array_equal(a['lake_id'],expected_lake) and np.array_equal(a['carrand_lake_id'],expected_lake)
            background+=len(ids);water+=int(wet.sum());island+=int(isl.sum());floors+=int(np.isfinite(a['carrand_minimum_land_height_m']).sum())
            plain+=int(a['carrand_plain_active'].sum());shifted+=int((a['carrand_feature_shift_m']>0).sum());source_bytes+=row['payload']['bytes']
            rows.append(dict(id=row['id'],bbox=box,cells=len(ids),payload=row['payload']))
    checks.update(all_tile_cells_covered_once=bool(seen.all()) and source_cells+background==7746264,
        all_physical_controls_covered=bool(physical_seen.all()),background_count_exact=background==5362355,
        all_water_cells_exact=water==276483,all_island_cells_exact=island==155,
        all_scheduled_tiles_once=sorted(r['id'] for r in rows)==sorted(r['id'] for r in plan['tiles']),
        ordinary_exports_below_cap=peak<268435456)
    checks={k:bool(v) for k,v in checks.items()};assert all(checks.values()),{k:v for k,v in checks.items() if not v}
    dest=report.parent/'CARRAND_NORTHERN_COMPLETE_SOURCE_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],checks=checks,parts=parts,background_tiles=rows,native_bbox=b,native_shape=list(shape),
        complete_source_cells=source_cells+background,movable_source_cells=source_cells,background_cells=background,water_cells=water,island_cells=island,
        background_plain_cells=plain,background_shifted_feature_cells=shifted,background_floor_cells=floors,
        saved_source_bytes=source_bytes,background_export_seconds=seconds,maximum_background_peak_mib=peak/1048576.,
        coverage_sha256=hashlib.sha256(np.packbits(seen,axis=1,bitorder='little').tobytes()).hexdigest(),
        complete_native_source_serialized=True,full_driver_prepared=False,whole_fits_complete=False,terrain_grown=False,terrain_adopted=False,
        scope='All source cells of the actual connected-group tile saved exactly once, with original movable arrays reused. Every fixed water/island source/reference/physical value and all production lake IDs independently checked. Driver pre-growth transforms, resampling, physical growth and whole fits remain.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
