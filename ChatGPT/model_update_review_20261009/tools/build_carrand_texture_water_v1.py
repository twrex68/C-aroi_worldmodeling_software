"""Build shared current physical-water supports and exact original EDT donors."""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def ref(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['water_plan']));assert plan['passed']
    binding=load_json(bound(cfg['inputs']['source_binding']));partition=binding['inputs']['partition']
    assert file_identity(ROOT/partition['path'])['sha256']==partition['sha256']
    with np.load(ROOT/partition['path'],allow_pickle=False) as f:cls=f['cls']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    checks={};supports=[];rows=[]
    for group in plan['groups']:
        cb=group['bbox'];h=cb[1]-cb[0];w=cb[3]-cb[2]
        water=np.isin(cls[cb[0]:cb[1],cb[2]:cb[3]],(0,1,2));sampled=wet_count=dry_count=0
        for y in range(cb[0],cb[1],8):
            yy,xx=np.mgrid[y:min(y+8,cb[1]),cb[2]:cb[3]];yy=yy.ravel();xx=xx.ravel()
            for start in range(0,len(yy),1024):
                gy,gx=yy[start:start+1024],xx[start:start+1024]
                v=terrain.sample_native(gy,gx);wet=v['kind']==1;dry=(v['kind']==2)|(v['bank_core']&(v['bank_contributors']>0))
                ly,lx=gy-cb[0],gx-cb[2];water[ly[wet],lx[wet]]=True;water[ly[dry],lx[dry]]=False
                sampled+=len(gy);wet_count+=int(wet.sum());dry_count+=int(dry.sum())
        assert water.any() and sampled==h*w
        distance,indices=ndi.distance_transform_edt(~water,return_indices=True)
        payload=report.parent/('water_support_%02d_v1.npz'%group['id'])
        with payload.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(cb),packed_water=np.packbits(water,axis=1,bitorder='little'))
        supports.append(dict(id=group['id'],bbox=cb,payload=ref(payload),sampled_cells=sampled,physical_water_cells=wet_count,dry_control_cells=dry_count))
        for row in group['regions']:
            label=row['initial_region'];p=load_json(bound(row['context_control']));old=p['native_bbox'];core=p['core_bbox'];b=row['proposed_context_bbox']
            with np.load(bound(row['payload']),allow_pickle=False) as f:
                oldwater=f['effective_water'];um=f['post_saddle_domain']&(f['upl_type']>0);upl=f['upl_type']
            required=np.zeros(oldwater.shape,bool);required[core[0]-old[0]:core[1]-old[0],core[2]-old[2]:core[3]-old[2]]=True
            required=ndi.binary_dilation(required,np.ones((3,3),bool),iterations=20)&um&(upl==1)
            yy,xx=np.nonzero(required);gy,gx=yy+old[0],xx+old[2]
            omitted=np.minimum.reduce((gy-cb[0]+1,cb[1]-gy,gx-cb[2]+1,cb[3]-gx))
            # These supports lie strictly inside the native sheet. Each side
            # bounds the closest possible omitted cell, including ties.
            assert cb[0]>0 and cb[1]<7572 and cb[2]>0 and cb[3]<8192
            clear=omitted-distance[gy-cb[0],gx-cb[2]]
            sl=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]))
            wr=indices[0][sl].astype(np.int32)+cb[0];wc=indices[1][sl].astype(np.int32)+cb[2]
            local=dict(entire_old_context_water_exact=np.array_equal(oldwater,water[old[0]-cb[0]:old[1]-cb[0],old[2]-cb[2]:old[3]-cb[2]]),
                every_needed_donor_globally_proven=bool((clear>0).all()),all_selected_donors_water=bool(water[wr-cb[0],wc-cb[2]].all()),
                all_query_cells_in_saved_original_context=bool(len(gy)) and bool((gy>=old[0]).all() and (gx>=old[2]).all()),
                unchanged_original_core=core==row['core_bbox'])
            out=report.parent/('texture_region_%03d_water_donors_v1.npz'%label)
            with out.open('xb') as f:np.savez_compressed(f,native_bbox=np.asarray(b),water_row=wr,water_col=wc)
            dest=report.parent/('texture_region_%03d_water_donors_v1.json'%label)
            write_new_json(dest,dict(passed=all(local.values()),checks=local,initial_region=label,native_bbox=b,core_bbox=core,
                original_context=row['context_control'],original_context_payload=row['payload'],support_id=group['id'],support_bbox=cb,
                payload=ref(out),needed_cells=len(gy),minimum_clearance_px=float(clear.min()),unproven_cells=int((clear<=0).sum()),
                full_driver_prepared=False,scope='Exact original EDT water donor coordinates on proposed full context; strict omitted-edge clearance proves needed fjord-upland queries. No terrain or ownership changes.'))
            rows.append(dict(initial_region=label,control=ref(dest),payload=ref(out),passed=all(local.values()),needed_cells=len(gy),minimum_clearance_px=float(clear.min())))
            checks['region_%03d_complete_water_donors'%label]=all(local.values())
    checks['all24_regions_once']=sorted(r['initial_region'] for r in rows)==sorted(plan['regions']) and len(rows)==24
    dest=report.parent/'CARRAND_TEXTURE_WATER_DONORS_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],supports=supports,regions=rows,
        sampled_cells=sum(s['sampled_cells'] for s in supports),needed_cells=sum(r['needed_cells'] for r in rows),full_driver_prepared=False))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
