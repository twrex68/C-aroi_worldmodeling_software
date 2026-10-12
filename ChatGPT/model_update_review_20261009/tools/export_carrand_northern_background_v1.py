"""Save only held/background cells; reuse the existing complete movable source."""
import gc
import io
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_final_source_reader_v2 import FinalSourceReader
from carrand_registered_datum_v1 import RegionalDatum,registered
from carrand_source_support_v2 import rebase_stage_c
from carrand_lake_identity_v1 import migrate
from inspect_carrand_source_support_v1 import member_crops


def worker(report,profile):
    cfg=load_json(profile)
    for k,r in cfg['inputs'].items():assert file_identity(ROOT/r['path'])['sha256']==r['sha256'],k
    plan=read(cfg['inputs']['plan']);assert plan['passed'];part=next(r for r in plan['parts'] if r['part']==cfg['part'])
    group=read(plan['inputs']['group']);a=arrays(group['payload']);gb=group['native_bbox']
    own=np.unpackbits(a['packed_target_growth_domain'],axis=1,bitorder='little')[:,:gb[3]-gb[2]].astype(bool);del a
    physical=arrays(plan['payload']);py,px=np.divmod(physical['native_index'],8192)
    binding=read(cfg['inputs']['source_binding']);reader=FinalSourceReader(binding,cfg['dy_km'],cfg['dx_km']);datum=RegionalDatum(read(cfg['inputs']['datum_binding']))
    north=arrays(read(cfg['inputs']['northern_partition'])['payload']);levels=arrays(read(cfg['inputs']['northern_levels'])['payload']);ledger=read(cfg['inputs']['identities'])
    with np.load(ROOT/cfg['inputs']['scaffold']['path'],allow_pickle=False) as f:shore=f['native_shore_index'];floor=f['native_shore_minimum_m']
    sy=shore//datum.shape[1]+datum.origin[0];sx=shore%datum.shape[1]+datum.origin[1]
    land_masks=member_crops(ROOT/binding['inputs']['partition']['path'],'land_final',[t['bbox'] for t in part['tiles']])
    rows=[];total_bytes=0
    for tile,land in zip(part['tiles'],land_masks):
        box=tile['bbox'];fields,stats=reader.rectangle(box);shape=fields['z_start'].shape
        keep=~own[box[0]-gb[0]:box[1]-gb[0],box[2]-gb[2]:box[3]-gb[2]]
        yy,xx=np.mgrid[box[0]:box[1],box[2]:box[3]];index=(yy*8192+xx)[keep];assert len(index)==tile['cells']
        current_control={k:np.full(shape,0 if k in ('kind','feature_id') else np.nan,physical[k].dtype) for k in ('kind','feature_id','solid_m','water_m','depth_m')}
        hit=(py>=box[0])&(py<box[1])&(px>=box[2])&(px<box[3]);ry,rx=py[hit]-box[0],px[hit]-box[2]
        for k in current_control:current_control[k][ry,rx]=physical[k][hit]
        wet=current_control['kind']==1;island=current_control['kind']==2;assert not np.any((wet|island)&~keep)
        support=datum.rectangle(box);dry=land&~np.isin(fields['cls'],(0,1,2,3))&(fields['lake_id']==0)&~wet&~island
        minimum=np.full(shape,-np.inf,np.float32);use=(sy>=box[0])&(sy<box[1])&(sx>=box[2])&(sx<box[3]);minimum[sy[use]-box[0],sx[use]-box[2]]=floor[use]
        nmin=registered(levels['dry_bank_minimum_m'],levels['native_origin_yx'],box,np.nan);use=np.isfinite(nmin)&dry;minimum[use]=np.maximum(minimum[use],nmin[use])
        minimum[wet|island]=-np.inf
        allowed=keep&dry&(support['blend_weight']>0)
        support.update(eligible_land=allowed,selected_water=wet,water_surface_m=current_control['water_m'],minimum_land_height_m=minimum,binding=cfg['inputs']['datum_binding'])
        current,summary=rebase_stage_c(fields,fields['reference'],fields['cls'],support)
        # Existing fine island elevations are held design terrain. Do not carry
        # the regional mainland datum onto them or leave them classified as sea.
        current['z_start'][island]=current_control['solid_m'][island];current['carrand_reference_m'][island]=current_control['solid_m'][island]
        current['cls'][island]=12;current['protect'][island]=True
        codes=registered(north['feature_code'],north['native_origin_yx'],box)
        identity=migrate(fields['lake_id'],current_control['kind'],current_control['feature_id'],codes,ledger)
        current.update(carrand_water_surface_m=current_control['water_m'],carrand_water_bed_m=current_control['solid_m'],carrand_water_depth_m=current_control['depth_m'],
            carrand_water_feature_id=current_control['feature_id'],carrand_lake_id=identity['lake_id'],carrand_water_body_code=identity['water_body_code'],carrand_lake_identity_active=identity['active'],
            carrand_island_active=island,saral_design_fixed=wet|island,saral_fixed_bank=island,saral_design_active=wet|island,saral_design_target_m=current['z_start'].copy(),
            carrand_minimum_land_height_m=minimum,legacy_lake_id=fields['lake_id'],legacy_reference_m=fields['reference'],legacy_cls=fields['cls'])
        # The production ID field is explicit; legacy IDs remain separately saved.
        current['lake_id']=identity['lake_id'].astype(fields['lake_id'].dtype)
        untouched=keep&~allowed&~wet&~island
        checks=dict(all_background_heights_finite=bool(np.isfinite(current['z_start'][keep]).all()),
            all_background_floors_met=bool(np.all(current['z_start'][keep]>=minimum[keep]-.002)),
            exact_physical_water_source=np.array_equal(current['z_start'][wet],current_control['water_m'][wet].astype(np.float32)),
            exact_physical_island_source=np.array_equal(current['z_start'][island],current_control['solid_m'][island].astype(np.float32)),
            island_reference_exact=np.array_equal(current['carrand_reference_m'][island],current['z_start'][island]),
            islands_held_and_not_water=bool(np.all(current['protect'][island])) and not current['carrand_selected_water'][island].any(),
            islands_dry_class_no_lake=bool(np.all(current['cls'][island]==12)) and not current['lake_id'][island].any(),
            all_physical_controls_outside_movable_source=not np.any((wet|island)&~keep),
            uncarried_background_start_unchanged=np.array_equal(current['z_start'][untouched],fields['z_start'][untouched]),
            relative_growth_fields_unchanged=all(np.array_equal(current[k][keep],fields[k][keep]) for k in ('u_shape','k_mult','d_mult','acc_crit_km2','upl_group','upl_type')))
        assert all(checks.values()),(tile['id'],checks)
        saved={k:v[keep] for k,v in current.items()};saved['native_index']=index
        buf=io.BytesIO();np.savez_compressed(buf,**saved);encoded=buf.getvalue();total_bytes+=len(encoded);assert total_bytes<7*1024*1024,'Output guard'
        dest=report.parent/(tile['id']+'_source_v1.npz')
        with dest.open('xb') as f:f.write(encoded)
        rows.append(dict(**tile,source_context=stats,carry_summary=summary,checks=checks,water_cells=int(wet.sum()),island_cells=int(island.sum()),
            plain_cells=int(current['carrand_plain_active'][keep].sum()),feature_shifted_cells=int((current['carrand_feature_shift_m'][keep]>0).sum()),floor_cells=int(np.isfinite(minimum[keep]).sum()),
            payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
        del fields,current,saved,support,current_control,encoded,buf;gc.collect()
    out=report.parent/'CARRAND_NORTHERN_BACKGROUND_PART_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],part=cfg['part'],tiles=rows,cells=sum(r['cells'] for r in rows),array_bytes=total_bytes,
        scope='Current-datum held background with separate physical water beds and accepted fixed island heights. No movable source re-export, no artificial query-edge outlets, no terrain evolution.'))
    write_new_json(report,dict(passed=True,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
